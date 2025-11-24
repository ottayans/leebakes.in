from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
import stripe
from django.conf import settings

from main.models import Address
from .models import CartItem, Order, Cart, Transaction
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.contrib import messages
from decouple import config
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from decouple import config

from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.core.mail import EmailMultiAlternatives
stripe.api_key = config("STRIPE_SECRET_KEY")


def current_cart(request):
    cart = Cart.get_current_cart(request)
    return {"current_cart": cart}


def cart(request):
    cart = Cart.get_current_cart(request)
    return render(
        request,
        "cart/cart.html",
        {
            "cart": cart,
        },
    )


@login_required
def chekout_view(request):
    cart = Cart.get_current_cart(request)
    if not cart.cartitem_set.all():
        return redirect("cart:cart")
    return render(
        request,
        "cart/checkout.html",
        {
            "cart": cart,
        },
    )


def remove_from_cart(request, cart_item_id):
    cart_item = get_object_or_404(CartItem, id=cart_item_id)
    cart_item.delete()
    return redirect("cart:cart")


def update_cart_item(request, cart_item_id):
    cart_item = CartItem.objects.get(id=cart_item_id)
    if cart_item.user == request.user and request.method == "POST":
        quantity = request.POST.get("quantity", 1)
        cart_item.quantity = quantity
        cart_item.save()
    return redirect("cart:cart")



@login_required
def place_order_view(request):
    if request.method == "POST":
        address_id = request.POST.get("address")
        payment_method = request.POST.get("payment_method")
        delivery_date = request.POST.get("delivery_date")

        if not address_id or not payment_method or not delivery_date:
            context = {"error_message": "Please fill in all required fields"}
            return render(request, "your_template.html", context, status=400)

        cart = Cart.get_current_cart(request)

        if not cart.cartitem_set.all():
            context = {"error_message": "Your cart is empty"}
            return render(request, "cart/checkout.html", context)

        address = get_object_or_404(Address, id=address_id)

        # Use the destination coordinates directly

        with transaction.atomic():
            try:
                order = Order.objects.get(cart=cart)
                order.delivery_date = delivery_date
            except Order.DoesNotExist:
                order = Order.objects.create(cart=cart, delivery_date=delivery_date)

            order.address = address.address_display
            order.address_id = address
            order.payment_method = payment_method

            # Redirect to payment gateway logic here
            order.order_status = "payment-pending"
            cart.is_placed = True
            cart.save()
            order.save()

            return redirect("cart:payment", pk=order.pk)

        return redirect("cart:orders")  # Render success page on order placement

    messages.success(
        request, "Order placed successfully."
    )  # Add a message if no orders are available

    return render(request, "cart/checkout.html")


@login_required
def orders_view(request):
    orders = Order.objects.filter(cart__user=request.user).order_by("-id")
    context = {
        "current": orders.filter(
            order_status__in=[
                "pending",
                "payment-pending",
                "placed",
                "processing",
                "shipped",
            ]
        ),
        "old": orders.filter(order_status__in=["delivered", "cancelled", "declined"]),
    }
    return render(request, "cart/orders.html", context)


# payments
stripe.api_key = config("STRIPE_SECRET_KEY")


def payemnt_view(request, pk):
    order = get_object_or_404(Order, pk=pk)
    t = Transaction.objects.create(order=order)
    host = request.get_host()
    image_url = f"http://{host}{order.cart.cartitem_set.first().product.image.url}"
    print(image_url)
    session = stripe.checkout.Session.create(
        line_items=[
            {
                "price_data": {
                    "currency": "inr",
                    "unit_amount": int(order.cart.subtotal * 100),
                    "product_data": {"name": "Cakes", "images": [image_url]},
                },
                "quantity": 1,
            },
        ],
        mode="payment",
        success_url=f"http://{host}{reverse('cart:payment_success',  kwargs={'uuid': t.uid})}",
        cancel_url=f"http://{host}{reverse('cart:payment_cancelled',  kwargs={'uuid': t.uid})}",
        metadata={"transaction_id": t.uid},
    )
    t.session_id = session.id
    t.save()
    return redirect(session.url, code=303)


def payment_success(request, uuid):
    return render(request, "cart/payment_confirmation.html", {"status": "success"})


def payment_cancelled(request, uuid):
    t = Transaction.objects.get(uid=uuid)
    order = t.order
    with transaction.atomic():
        order.status = "pending"
        order.save()
        cart = order.cart
        cart.is_placed = False
        cart.save()
        print(cart.is_placed, "chaged ")

    return render(request, "cart/payment_confirmation.html", {"status": "faild"})


@csrf_exempt
def webhook_for_payment(request):
    payload = request.body
    sig_header = request.META["HTTP_STRIPE_SIGNATURE"]
    event = None

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, config("WEBHOOK_SECRET_KEY")
        )
    except ValueError as e:
        # Invalid payload
        print(e)
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError as e:
        # Invalid signature
        print(e)
        return HttpResponse(status=400)
    print()
    # Handle the checkout.session.completed event
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]

        # Fulfill the purchase...
        fulfill_order(session)
    # Handle the checkout.session.completed event
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]

        # Save an order in your database, marked as 'awaiting payment'

        # Check if the order is already paid (for example, from a card payment)
        #
        # A delayed notification payment will have an `unpaid` status, as
        # you're still waiting for funds to be transferred from the customer's
        # account.
        if session.payment_status == "paid":
            # Fulfill the purchase
            fulfill_order(session)

    elif event["type"] == "checkout.session.async_payment_succeeded":
        session = event["data"]["object"]

        # Fulfill the purchase
        fulfill_order(session)

    elif event["type"] == "checkout.session.async_payment_failed":
        session = event["data"]["object"]

        # Send an email to the customer asking them to retry their order
        email_customer_about_failed_payment(session)

    return HttpResponse(status=200)


def fulfill_order(session):
    transaction_id = session["metadata"]["transaction_id"]
    t = Transaction.objects.get(uid=transaction_id)
    order = t.order
    order.order_status = "placed"
    order.save()
    send_email_with_template(
        f"Your Order is{order.status}",
        "cart/mail.html",
        {"order": order, "greetings": f"Hi { str(order.cart.user) }"},
        order.cart.user.username,
    )
    send_email_with_template(
        "New Order is Placed",
        "cart/mail.html",
        {"order": order, "greetings": "New Oreder Placed"},
        settings.DEFAULT_FROM_EMAIL,
    )


def email_customer_about_failed_payment(session):
    transaction_id = session["metadata"]["transaction_id"]
    t = Transaction.objects.get(uid=transaction_id)
    order = t.order
    order.order_status = "payment-faild"
    order.save()
    # mail customer that payment faild


# def send_mail1():

#     a=send_mail(
#     "Your order has ",
#     "Here is the message.",
#     "leenascakewalk@gmail.com",
#     ["ajinasanthosh97@gmail.com"],
#     fail_silently=False,

#     )
#     print(a)


def send_email_with_template(subject, template_name, context, to_email):
    html_content = render_to_string(template_name, context)
    text_content = strip_tags(
        html_content
    )  # This strips the HTML content to create plain text

    email = EmailMultiAlternatives(
        subject, text_content, settings.DEFAULT_FROM_EMAIL, [to_email]
    )
    email.attach_alternative(html_content, "text/html")
    email.send()


def mail_test(request):
    order = Order.objects.get(id=19)
    return render(
        request,
        "cart/mail.html",
        {"order": order, "greetings": f"Hi { str(order.cart.user) }"},
    )

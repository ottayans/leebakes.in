from rest_framework.views import APIView
from rest_framework.generics import DestroyAPIView
from rest_framework.response import Response
from rest_framework import status
from cart.models import Cart, CartItem, Order
from .serializers import OrderSerializer, AddressSerializer, PINCodeSerializer
from rest_framework import generics
from main.models import Address, ProductPrice, Product


class DeleteCartItem(DestroyAPIView):

    def get_queryset(self):
        cart = Cart.get_current_cart(self.request)
        return  CartItem.objects.filter(cart=cart)

class AddToCartView(APIView):
    def post(self, request):
        data = request.data

        # Get or create the current cart
        current_cart = Cart.get_current_cart(request)

        # Extract data from request
        product = data.get("product")
        price = data.get("price")

        try:
            product = Product.objects.get(id=product)
            price = ProductPrice.objects.get(id=price)
        except Product.DoesNotExist:
            return Response(
                "Invalid Product ID",
                status=status.HTTP_400_BAD_REQUEST,
            )
        except ProductPrice.DoesNotExist:
            return Response(
                "Invalid price ID",
                status=status.HTTP_400_BAD_REQUEST,
            )
        quantity = data.get("quantity", 1)
        eggless = data.get("eggless", False)
        message = data.get("message")

        current_cart.add_item(product, price, quantity, eggless, message)
        # Create or update the cart item

        return Response(
            {"items_count": current_cart.cartitem_set.all().count()},
            status=status.HTTP_201_CREATED,
        )


class OrderStatusUpdateAPIView(generics.UpdateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)


class AddressCreateView(APIView):
    def post(self, request, *args, **kwargs):
        serializer = AddressSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)  # Assuming user is authenticated
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class AddressDeleteView(DestroyAPIView):
    model = Address
    
    def get_queryset(self):
        user = self.request.user
        qs = Address.objects.filter(user=user)
        return qs

class DistanceCheckAPIView(APIView):
    def post(self, request, *args, **kwargs):
        serializer = PINCodeSerializer(data=request.data)
        if serializer.is_valid():
            pin_code = serializer.validated_data.get("pin_code")
            # Perform distance calculation or any other logic here
            # For example:
            if is_deliverable(pin_code):
                return Response({"status": True, "message": "Delivary Available"})
            else:
                return Response(
                    {
                        "status": False,
                        "message": "Delivary not available for this pincode",
                    }
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


def is_deliverable(pincode):
    return 682000 <= int(pincode) <= 686999

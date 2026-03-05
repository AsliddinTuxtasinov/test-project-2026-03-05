import logging
from django.db import models, transaction
from rest_framework import generics, permissions, response, status, serializers

logger = logging.getLogger(__name__)


class BaseModel(models.Model):
    # ex: ID , UUID
    created_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True


class User(BaseModel):
    username = models.CharField(max_length=255)
    balance = models.DecimalField(max_digits=20, decimal_places=2)


class ExchangeTransaction(BaseModel):
    to_user = models.ForeignKey(to=User, on_delete=models.CASCADE, related_name="exchange_to_user")
    from_user = models.ForeignKey(to=User, on_delete=models.CASCADE, related_name="exchange_from_user")
    amount = models.DecimalField(max_digits=20, decimal_places=2)


class ExchangeBalanceSerializer(serializers.ModelSerializer):
    class Meta:
        models = ExchangeTransaction
        fields = ["amount", "to_user"]


class ExchangeBalance(generics.GenericAPIView):
    queryset = User.objects.filter(balance__is_null=False)
    serializer_class = ExchangeBalanceSerializer
    permission_classes = [permissions.IsAuthenticated]

    @staticmethod
    def create_exchange_action(amount, to_user, from_user):
        try:
            with transaction.atomic():
                from_user.balance -= amount
                from_user.save(update_fields=["balance"])

                to_user.balance += amount
                to_user.save(update_fields=["balance"])

                ExchangeTransaction.objects.create(
                    from_user=from_user, to_user=to_user, amount=amount
                )

            return True, None

        except Exception as e:
            logger.error(msg=f"create_exchange_action -> ExchangeBalance err: {e}")
            return False, {"success": False, "err_msg": str(e)}

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(request.data)
        serializer.is_valid(raise_exception=True)

        amount = serializer.validated_data.get("amount")
        to_user = serializer.validated_data.get("to_user")
        from_user = (
            self.queryset.select_for_update()
            .filter(username=request.user.username, balance__gte=amount)
            .first()
        )

        if not from_user:
            return response.Response(data={
                "success": False,
                "err_msg": "user has not enough money !"
            }, status=status.HTTP_400_BAD_REQUEST)

        is_ok, err = self.create_exchange_action(amount, to_user, from_user)
        if not is_ok:
            return response.Response(data=err, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return response.Response(data={
            "success": True, "err_msg": None
        }, status=status.HTTP_200_OK)

from django.db import models


class CartSession(models.Model):
    cart_session_id = models.AutoField(primary_key=True)
    customer_id = models.IntegerField()
    product_id = models.IntegerField()
    quantity = models.IntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)
    removed_at = models.DateTimeField(null=True, blank=True)
    purchased_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'cart_sessions'
        managed = False

    def __str__(self):
        return f"Cart {self.cart_session_id}: Customer {self.customer_id} - Product {self.product_id}"


class BuyHistory(models.Model):
    purchase_id = models.AutoField(primary_key=True)
    order_id = models.CharField(max_length=255, null=True, blank=True)
    customer_id = models.IntegerField()
    product_id = models.IntegerField()
    seller_id = models.IntegerField(null=True, blank=True)
    quantity = models.IntegerField(default=1)
    price_at_purchase = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    total_price = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    purchased_at = models.DateTimeField(null=True, blank=True)
    delivery_date = models.DateTimeField(null=True, blank=True)
    review_id = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'buy_histories'
        managed = False
        ordering = ['-purchased_at']

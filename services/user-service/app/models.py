from django.db import models


class Customer(models.Model):
    customer_id = models.IntegerField(primary_key=True)
    full_name = models.CharField(max_length=255, null=True, blank=True)
    avatar_url = models.CharField(max_length=1000, null=True, blank=True)
    joined_time = models.DateTimeField(null=True, blank=True)
    total_reviews = models.IntegerField(default=0)
    total_thanks = models.IntegerField(default=0)
    group_id = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'customers'
        managed = False

    def __str__(self):
        return self.full_name or f"Customer {self.customer_id}"


class UserInteraction(models.Model):
    interaction_id = models.BigAutoField(primary_key=True)
    customer_id = models.IntegerField()
    product_id = models.IntegerField()
    action_type = models.CharField(max_length=20)
    rating = models.IntegerField(null=True, blank=True)
    quantity = models.IntegerField(default=1)
    session_id = models.CharField(max_length=255, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'user_interactions'
        managed = False
        ordering = ['-timestamp']

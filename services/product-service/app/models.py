from django.db import models


class Category(models.Model):
    category_id = models.IntegerField(primary_key=True)
    category_name = models.CharField(max_length=255)
    parent = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True,
        db_column='parent_id', related_name='children'
    )
    url_key = models.CharField(max_length=255, unique=True, null=True, blank=True)
    level = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'categories'
        managed = False

    def __str__(self):
        return self.category_name


class Seller(models.Model):
    seller_id = models.IntegerField(primary_key=True)
    seller_name = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sellers'
        managed = False

    def __str__(self):
        return self.seller_name or f"Seller {self.seller_id}"


class Product(models.Model):
    product_id = models.IntegerField(primary_key=True)
    product_name = models.CharField(max_length=500)
    short_description = models.TextField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True,
        db_column='category_id', related_name='products'
    )
    seller = models.ForeignKey(
        Seller, on_delete=models.SET_NULL, null=True, blank=True,
        db_column='seller_id', related_name='products'
    )
    price = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    stock = models.IntegerField(default=0)
    rating_average = models.FloatField(default=0)
    review_count = models.IntegerField(default=0)
    quantity_sold = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'products'
        managed = False
        ordering = ['-quantity_sold']

    def __str__(self):
        return self.product_name


class ProductImage(models.Model):
    image_id = models.AutoField(primary_key=True)
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE,
        db_column='product_id', related_name='images'
    )
    base_url = models.CharField(max_length=1000, null=True, blank=True)
    large_url = models.CharField(max_length=1000, null=True, blank=True)
    medium_url = models.CharField(max_length=1000, null=True, blank=True)
    small_url = models.CharField(max_length=1000, null=True, blank=True)
    thumbnail_url = models.CharField(max_length=1000, null=True, blank=True)

    class Meta:
        db_table = 'product_images'
        managed = False


class Customer(models.Model):
    """Read-only reference for reviews — owned by user-service."""
    customer_id = models.IntegerField(primary_key=True)
    full_name = models.CharField(max_length=255, null=True, blank=True)
    avatar_url = models.CharField(max_length=1000, null=True, blank=True)

    class Meta:
        db_table = 'customers'
        managed = False


class Review(models.Model):
    review_id = models.IntegerField(primary_key=True)
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE,
        db_column='product_id', related_name='reviews'
    )
    customer = models.ForeignKey(
        Customer, on_delete=models.CASCADE,
        db_column='customer_id', related_name='reviews'
    )
    rating = models.IntegerField(null=True, blank=True)
    title = models.CharField(max_length=500, null=True, blank=True)
    content = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=50, null=True, blank=True)
    thank_count = models.IntegerField(default=0)
    comment_count = models.IntegerField(default=0)
    seller = models.ForeignKey(
        Seller, on_delete=models.SET_NULL, null=True, blank=True,
        db_column='seller_id'
    )
    delivery_rating = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'reviews'
        managed = False
        ordering = ['-created_at']

    def __str__(self):
        return f"Review {self.review_id} - {self.rating}★"

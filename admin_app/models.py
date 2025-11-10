from django.db import models
from django.utils.text import slugify

# Create your models here.


# 1. CATEGORY MODEL
class Category(models.Model):
    name = models.CharField(max_length=255)  # e.g., "Skin", "Hair", "Dresses"
    description=models.CharField(max_length=500)
    image=models.ImageField(upload_to='category/')
    slug = models.SlugField(unique=True)
    
    def __str__(self):
        return self.name


# 2. SUBCATEGORY / PRODUCT USE
class SubCategory(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='subbrands')
    name = models.CharField(max_length=255)  # e.g., "Cleansers", "Shampoo", "Maxi Dress"
    description=models.CharField(max_length=500)
    image=models.ImageField(upload_to='subcategory/')
    slug = models.SlugField(blank=True, null=True)  # remove unique=True for now

    def __str__(self):
        return self.name


# 4. MAIN PRODUCT MODEL
class Product(models.Model):
    image = models.ImageField(upload_to='product_images/')
    name = models.CharField(max_length=255)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    category_type=models.CharField(max_length=100)
    subcategory = models.ForeignKey(SubCategory, on_delete=models.SET_NULL, null=True, blank=True ,related_name='subcategory')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    in_stock = models.BooleanField(default=True)
    quantity = models.PositiveIntegerField()
    concern=models.CharField(max_length=200)
    description = models.TextField()
    ingredients = models.TextField(blank=True)
    speciality = models.CharField(max_length=255, blank=True)  # e.g., "Cruelty Free", "Organic"
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def get_discount_percent(self):
        if self.discount_price:
            return int((1 - (self.discount_price / self.price)) * 100)
        return 0

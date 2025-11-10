from django.shortcuts import render, get_object_or_404,redirect
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib import auth
from admin_app.models import *
from Mistapp.models import *
from django.db.models import F
from django.http import HttpResponse
from django.db.models import Q


# Create your views here.

def index(request):
    categories=Category.objects.all()
    return render(request,'mistapp/index.html',{'categories':categories})



def subcategory(request, slug):
    category = get_object_or_404(Category, slug=slug)
    subbrands = category.subbrands.all()
    return render(request, 'mistapp/subcategory.html', {'category': category, 'subbrands': subbrands})

def product(request, slug):
    subcategories=get_object_or_404(SubCategory,slug=slug)
    products = subcategories.subcategory.all()
    return render(request, 'mistapp/products.html', {'subcategories':subcategories,'products': products})

def product_details(request,slug,name):
    subcategory = get_object_or_404(SubCategory, slug=slug)
    product = get_object_or_404(Product, name=name, subcategory=subcategory)
    words = product.description.split()
    lines = [' '.join(words[i:i+21]) for i in range(0, len(words), 21)]
    formatted_description = '<br>'.join(lines)
    return render(request,'mistapp/product_details.html',{'product':product,'formatted_description': formatted_description})

def register(request):
    if request.method=='POST':
        username=request.POST.get('username')
        # first_name=request.POST.get('firstname')
        # last_name=request.POST.get('lastname')
        email=request.POST.get('email')
        password=request.POST.get('password')
        confirmpassword=request.POST.get('confirmpassword')
        if password==confirmpassword:
            if User.objects.filter(username=username).exists():
                messages.info(request,"The username is already taken")
                return redirect('register')
            elif User.objects.filter(email=email).exists():
                messages.info("The mail is already taken")
                return redirect('register')
            else:
                user=User.objects.create_user(username=username,email=email,password=password)
                user.save()
                return redirect('login')
        else:
            messages.info('This password is not matching')
            return redirect(register)
    return render(request,'mistapp/register.html')

def login(request):
    if request.method=='POST':
        username=request.POST.get('username')
        password=request.POST.get('password')
        user=auth.authenticate(username=username,password=password)
        if user is not None:
            auth.login(request,user)
            return redirect('index')
        else:
            messages.info(request,'Please provide correct details')
            return redirect('login')
    return render(request,'mistapp/login.html')

def account_settings(request):
    return render(request,'mistapp/account_settings.html')

def logout(request):
    auth.logout(request)
    return redirect('index')


def add_to_cart(request, book_id):
    if not request.user.is_authenticated:
        return HttpResponse("You must be logged in to add items to the cart.", status=403)

    book = get_object_or_404(Product, id=book_id)
    book.refresh_from_db()  # Refresh stock from database

    if book.quantity <= 0:
        return HttpResponse("Sorry, this book is out of stock.", status=400)

    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_item, item_created = CartItem.objects.get_or_create(cart=cart, book=book)

    if item_created:
        cart_item.quantity = 1
    else:
        if cart_item.quantity < book.quantity:
            cart_item.quantity += 1
        else:
            return HttpResponse("Sorry, you've reached the maximum quantity for this item.", status=400)

    # ✅ Ensure we only reduce stock AFTER successfully increasing quantity
    updated_rows = Product.objects.filter(id=book_id, quantity__gt=0).update(quantity=F('quantity') - 1)

    if updated_rows == 0:
        return HttpResponse("Sorry, no more stock available.", status=400)

    cart_item.save()
    return redirect('cart')


def view_cart(request):
    products=Product.objects.all()
    if not request.user.is_authenticated:
        return HttpResponse("You must be logged in to view the cart.", status=403)

    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.cartitem_set.all()  

    total_price = sum(item.book.price * item.quantity for item in cart_items)
    total_items = sum(item.quantity for item in cart_items)  

    context = {
        'cart_items': cart_items,
        'total_price': total_price,
        'total_items': total_items,
        'products':products,
    }
    return render(request, 'mistapp/cart.html', context)

from django.db.models import F

def increase_quantity(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    book = cart_item.book

    if book.quantity >0 :
        cart_item.quantity+=1
        book.quantity-=1
        book.save()
        cart_item.save()
    else:
        return HttpResponse("Sorry, no more stocks available.")
    return redirect('cart')


def decrease_quantity(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    book = cart_item.book

    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        book.quantity += 1  # Restore stock when quantity decreases
        book.save()
        cart_item.save()
    else:
        return remove_from_cart(request, item_id)  # If only 1 left, remove it
    return redirect('cart')


def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    book = cart_item.book

    # Restore stock when removing the item
    book.quantity += cart_item.quantity
    book.save()

    cart_item.delete()
    return redirect('cart')

def subcategorysearch(request):
    query=None
    books=None
    if 'q' in request.GET:
        query=request.GET.get('q')
        books=SubCategory.objects.filter(Q(name__icontains=query) | Q(category__icontains=query)) # | Q(author__icontains=query)
    else:
        books=[]
    context={'books':books,'query':query}
    return render(request,'mistapp/subcategorysearch.html',context)
from django.db.models import F

def add_to_wishlist(request, product_id):
    if not request.user.is_authenticated:
        return HttpResponse("You must be logged in to add items to the wishlist.", status=403)

    product = get_object_or_404(Product, id=product_id)
    product.refresh_from_db()

    if product.quantity <= 0:
        return HttpResponse("This product is already in your wishlist", status=400)

    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    wishlist_item, created = WishlistItem.objects.get_or_create(wishlist=wishlist, product=product)

    if created:
        wishlist_item.quantity = 1
    else:
        wishlist_item.quantity += 1

    # Safely reduce stock only if it’s available
    updated = Product.objects.filter(id=product_id, quantity__gte=1).update(quantity=F('quantity') - 1)
    if not updated:
        return HttpResponse("Sorry, not enough stock.", status=400)

    wishlist_item.save()
    return redirect('wishlist')


def view_wishlist(request):
    if not request.user.is_authenticated:
        return HttpResponse("You must be logged in to view the wishlist.", status=403)

    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    wishlist_items = wishlist.wishlistitem_set.all()

    total_items = sum(item.quantity for item in wishlist_items)

    context = {
        'wishlist_items': wishlist_items,
        'total_items': total_items,
    }
    return render(request, 'mistapp/wishlist.html', context)


def remove_from_wishlist(request, item_id):
    wishlist_item = get_object_or_404(WishlistItem, id=item_id)
    product = wishlist_item.product

    # Restore stock
    product.quantity += wishlist_item.quantity
    product.save()

    wishlist_item.delete()
    return redirect('wishlist')

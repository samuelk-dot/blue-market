from django.db import models
from django.contrib.auth.models import User

class Product(models.Model):
    CATEGORY_CHOICES = [
        ("car", "Cars & Vehicles"),
        ("bike", "Bikes & Motorcycles"),
        ("heavy_fleet", "Trailers, Lorries & Buses"),
        ("spare_part", "Heavy Spare Parts"),
    ]

    TRANSMISSION_CHOICES = [
        ("automatic", "Automatic"),
        ("manual", "Manual"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default="car")
    description = models.TextField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Detailed Vehicle & Equipment Specs
    year = models.IntegerField(null=True, blank=True)
    location = models.CharField(max_length=100, null=True, blank=True)
    mileage = models.IntegerField(null=True, blank=True, help_text="Mileage in KM")
    engine_cc = models.IntegerField(null=True, blank=True, help_text="Engine capacity in CC")
    transmission = models.CharField(max_length=20, choices=TRANSMISSION_CHOICES, default="automatic", null=True, blank=True)
    fuel_type = models.CharField(max_length=50, null=True, blank=True, help_text="e.g. Petrol, Diesel, Hybrid, Electric")
    running_cost_specs = models.TextField(null=True, blank=True, help_text="Detailed specs, fuel economy, service cost")
    inspection_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, null=True, blank=True)
    port_clearing_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, null=True, blank=True)
    fob_price = models.DecimalField(max_digits=12, decimal_places=2, default=0.00, null=True, blank=True)
    
    @property
    def stock_id(self):
        return f"VNG-{1000 + self.id}"

    @property
    def total_price(self):
        return (self.price or 0) + (self.inspection_fee or 0) + (self.port_clearing_fee or 0)
    image_url = models.URLField(max_length=1000, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"

from django.db import models
from django.contrib.auth.models import User

class VehicleListing(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='listings')

    # Core Identity
    make = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    display_name = models.CharField(max_length=100, blank=True, null=True)
    year = models.IntegerField(null=True, blank=True)

    # Identification & Documentation
    chassis_number = models.CharField(max_length=100, blank=True, null=True)
    registration_number = models.CharField(max_length=50, blank=True, null=True)
    engine_number = models.CharField(max_length=100, blank=True, null=True)
    stock_mode = models.CharField(
        max_length=20,
        choices=[('hard', 'Hard Stock'), ('soft', 'Soft Stock')],
        default='hard'
    )

    # Specs & Performance
    fuel_type = models.CharField(max_length=30, blank=True, null=True)
    body_type = models.CharField(max_length=30, blank=True, null=True)
    drivetrain = models.CharField(max_length=30, blank=True, null=True)
    engine_cc = models.IntegerField(null=True, blank=True)
    transmission = models.CharField(max_length=30, blank=True, null=True)

    # Condition & Mileage
    usage_condition = models.CharField(max_length=50, blank=True, null=True)
    mileage = models.IntegerField(null=True, blank=True)
    description = models.TextField(blank=True, null=True)

    # 7. Pricing & Terms
    listing_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    is_negotiable = models.BooleanField(default=False)
    trade_in_accepted = models.BooleanField(default=False)
    asset_financing_available = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_ready_for_marketing(self):
        """Validates if essential marketing attributes exist."""
        return all([
            self.year,
            self.listing_price,
            self.mileage,
            self.fuel_type,
            self.body_type,
            self.transmission,
            self.usage_condition,
            self.images.exists()
        ])

    @property
    def is_ready_for_closure(self):
        """Validates legal fields required for generating Sale Agreements/Invoices."""
        return all([
            self.chassis_number,
            self.registration_number
        ])

# Model for up to 5 additional gallery images (File or URL)
class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name='images', on_delete=models.CASCADE)
    image_file = models.ImageField(upload_to='product_images/', blank=True, null=True)
    image_url = models.URLField(max_length=1000, blank=True, null=True)

    def get_image(self):
        if self.image_file:
            return self.image_file.url
        return self.image_url or ''

class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    def total_price(self):
        return self.product.price * self.quantity

class VendorProfile(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('mpesa', 'M-Pesa Mobile Money'),
        ('paypal', 'PayPal Account'),
        ('card', 'Credit / Debit Card Payout'),
        ('bank', 'Bank Account Transfer'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='vendor_profile')
    store_name = models.CharField(max_length=100, blank=True)
    payout_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='mpesa')

    account_holder_name = models.CharField(max_length=100, blank=True)
    mpesa_phone_number = models.CharField(max_length=20, blank=True, null=True, help_text="Format: 07XXXXXXXX")
    paypal_email = models.EmailField(blank=True, null=True)
    card_or_account_number = models.CharField(max_length=50, blank=True, null=True, help_text="Card number or Bank account")
    bank_name = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Payout Info ({self.get_payout_method_display()})"

class Order(models.Model):
    PAYMENT_TYPE_CHOICES = [
        ('mpesa', 'M-Pesa Express'),
        ('paypal', 'PayPal Checkout'),
        ('card', 'Credit / Debit Card (Visa, Mastercard)'),
    ]

    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPE_CHOICES, default='card')
    is_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} - {self.product.name} via {self.get_payment_type_display()}"

from django.db import models

class VehicleProduct(models.Model):
    title = models.CharField(max_length=200)
    base_cif_usd = models.DecimalField(max_digits=10, decimal_places=2)  # Overseas CIF cost (USD)
    crsp_kes = models.DecimalField(max_digits=12, decimal_places=2)      # KRA CRSP retail value (KES)
    engine_cc = models.IntegerField()
    year_of_first_reg = models.IntegerField()
    is_motorcycle = models.BooleanField(default=False)
    
    # Custom hot deal profit target (KSh 100k - 500k)
    target_profit_kes = models.DecimalField(max_digits=10, decimal_places=2, default=150000.00)

    @property
    def calculate_landed_price(self):
        usd_to_kes = 130.00  # Exchange rate multiplier
        base_cost_kes = float(self.base_cif_usd) * usd_to_kes
        
        # 1. KRA Age Depreciation
        age = 2026 - self.year_of_first_reg
        depreciation = min(0.65, age * 0.10)  # Max 65% depreciation
        customs_value = float(self.crsp_kes) * (1 - depreciation) / 1.5
        
        # 2. Dynamic Rates for Motorcycles vs Cars
        if self.is_motorcycle:
            import_duty_rate = 0.25
            excise_duty = 12950.00  # KRA flat motorcycle excise tax
            shipping_clearing_kes = 35000.00  # Lower shipping cost for bikes
            ntsa_fee_kes = 1850.00
        else:
            # Passenger vehicles
            import_duty_rate = 0.35
            
            # Excise duty bands based on Engine CC
            if self.engine_cc <= 1500:
                excise_rate = 0.20
            elif self.engine_cc <= 3000:
                excise_rate = 0.25
            else:
                excise_rate = 0.35
                
            excise_duty = (customs_value * (1 + import_duty_rate)) * excise_rate
            shipping_clearing_kes = 120000.00
            ntsa_fee_kes = 3500.00
        
        # 3. KRA Import Duty, VAT, IDF, and RDL
        import_duty = customs_value * import_duty_rate
        vat = (customs_value + import_duty + excise_duty) * 0.16
        idf_rdl = customs_value * 0.045  # 2.5% IDF + 2.0% RDL
        
        total_kra_taxes = import_duty + excise_duty + vat + idf_rdl
        
        # 4. Final Total Calculated Price
        final_price = base_cost_kes + total_kra_taxes + shipping_clearing_kes + ntsa_fee_kes + float(self.target_profit_kes)
        
        return round(final_price, -3)  # Rounded to nearest 1,000 KSh
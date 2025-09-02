from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User


# ========================================
# Admin Model
# ========================================
# Extends the User model to include admin-specific information and permissions.
class Admin(models.Model):
    admin_id = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        primary_key=True
    )  # Links to a User who is an admin
    permissions = models.JSONField()  # JSON field to store various admin permissions
    assigned_at = models.DateTimeField(auto_now_add=True)  # Timestamp when the admin role was assigned

    def __str__(self):
        # Use 'username' instead of 'name' as the default User model does not have a 'name' field
        return f'Admin: {self.admin_id.username}'

    class Meta:
        db_table = 'Admins'


# ========================================
# AdoptionCenter Model
# ========================================

STATUS_CHOICES = [
    ('PENDING', 'Pending'),
    ('APPROVED', 'Approved'),
    ('DECLINED', 'Declined'),
]


# Represents an adoption center that houses pets available for adoption.
class AdoptionCenter(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('declined', 'Declined'),
    ]

    center_id = models.AutoField(primary_key=True)
    owner = models.ForeignKey(
        User,  # Reference via settings
        on_delete=models.CASCADE,
        related_name='owned_by',
        null=True,
        blank=True
    )
    name = models.CharField(max_length=255, unique=True)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    address = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    website = models.CharField(max_length=255, blank=True, null=True)
    profile_picture = models.URLField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    unique_code = models.CharField(max_length=8, unique=True, blank=True, null=False)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'AdoptionCenters'


# ========================================
# Pet Model
# ========================================
# Represents a pet available for adoption.
class Pet(models.Model):
    pet_id = models.AutoField(primary_key=True)  # Unique identifier for each pet
    center = models.ForeignKey(
        AdoptionCenter,
        on_delete=models.CASCADE
    )  # The adoption center where the pet is housed
    name = models.CharField(max_length=255)
    species = models.CharField(max_length=100)
    breed = models.CharField(max_length=100, blank=True, null=True)
    age = models.IntegerField(blank=True, null=True)

    # Choices for the pet's gender
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Unknown', 'Unknown'),
    ]
    gender = models.CharField(max_length=7, choices=GENDER_CHOICES)

    # Choices for the pet's size
    SIZE_CHOICES = [
        ('Small', 'Small'),
        ('Medium', 'Medium'),
        ('Large', 'Large'),
        ('Extra Large', 'Extra Large'),
    ]
    size = models.CharField(
        max_length=11,
        choices=SIZE_CHOICES,
        blank=True,
        null=True
    )  # Size category of the pet

    color = models.CharField(max_length=100, blank=True, null=True)
    # Choices for the pet's adoption status
    ADOPTION_STATUS_CHOICES = [
        ('Available', 'Available'),
        ('Pending', 'Pending'),
        ('Adopted', 'Adopted'),
    ]
    adoption_status = models.CharField(
        max_length=9,
        choices=ADOPTION_STATUS_CHOICES,
        default='Available'
    )  # Current adoption status of the pet

    description = models.TextField(blank=True, null=True)
    # Removed photo_url field
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # New fields
    compatibility = models.TextField(blank=True, null=True)
    health = models.TextField(blank=True, null=True)
    personality = models.TextField(blank=True, null=True)
    weight = models.FloatField(default=0.0)

    def __str__(self):
        return self.name

    def clean(self):
        if self.age is not None and self.age < 0:
            raise ValidationError('Age cannot be negative.')

        if self.weight is not None and self.weight < 0:
            raise ValidationError('Weight cannot be negative.')

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'Pets'


# ========================================
# Favorite Model
# ========================================
# Intermediate model for the Many-to-Many relationship between User and Pet.
# Represents pets that a user has marked as favorites.
class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)  # Reference via settings
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)  # The pet that was favorited
    favorited_at = models.DateTimeField(auto_now_add=True)  # Timestamp when the pet was favorited

    class Meta:
        unique_together = ('user', 'pet')  # Ensures a user can favorite a pet only once
        db_table = 'Favorites'

    def __str__(self):
        return f'{self.user.username} favorited {self.pet.name}'


# ========================================
# Adoption Model
# ========================================
# Represents an adoption application submitted by a user for a specific pet.
class Adoption(models.Model):
    adoption_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)  #
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)
    application_date = models.DateTimeField(auto_now_add=True)

    # Choices for the adoption application's status
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]
    status = models.CharField(
        max_length=8,
        choices=STATUS_CHOICES,
        default='Pending'
    )  # Current status of the adoption application

    notes = models.TextField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Adoption {self.adoption_id} by {self.user.username} for {self.pet.name}'

    class Meta:
        db_table = 'Adoptions'


# ========================================
# Profile Model
# ========================================
# Represents additional user details such as phone number.

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return self.user.username

# ========================================
# Pet Image
# ========================================
# Represents image/s for the created pets.
class PetImage(models.Model):
    pet = models.ForeignKey(Pet, related_name='images', on_delete=models.CASCADE)
    image_url = models.URLField()  # Stores the URL to the MinIO bucket image

    def __str__(self):
        return self.image_url
    
    class Meta:
        db_table = 'pet_image'

# ========================================
# Adoption Center Image
# ========================================
# Represents image/s for the created centers.
class AdoptionCenterImage(models.Model):
    adoption_center = models.ForeignKey(AdoptionCenter, related_name='images', on_delete=models.CASCADE)
    image_url = models.URLField()  # Stores the URL to the MinIO bucket image

    def __str__(self):
        return self.image_url
    
    class Meta:
        db_table = 'adoption_center_image'

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()

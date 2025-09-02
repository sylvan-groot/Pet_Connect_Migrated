import string
from random import random, choices

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.contrib.auth.hashers import make_password
from rest_framework import serializers
from pets.apiModels.models import AdoptionCenter
from rest_framework.validators import UniqueValidator
from django.contrib.auth.models import User


class ShelterSerializer(serializers.ModelSerializer):
    owner = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), required=True)

    email = serializers.EmailField(
        required=True,
        validators=[UniqueValidator(queryset=AdoptionCenter.objects.all(), message="This email is already in use.")]
    )

    class Meta:
        model = AdoptionCenter
        fields = [
            'center_id',
            'owner',
            'name',
            'email',
            'phone_number',
            'address',
            'description',
            'website',
            'profile_picture',
            'status',
            'created_at',
            'updated_at',
            'unique_code'
        ]
        read_only_fields = ('center_id', 'status', 'created_at', 'updated_at')

    def create(self, validated_data):
        """
        Override the default create method to handle password hashing.
        """
        try:
            password = validated_data.pop('password', None)
            adoption_center = AdoptionCenter(**validated_data)
            adoption_center.unique_code = self.generate_unique_code()
            if password:
                adoption_center.password_hash = make_password(password)
            adoption_center.save()
            return adoption_center
        except Exception as e:
            raise

    def update(self, instance, validated_data):
        """
        Override the default update method to handle password hashing if password is provided.
        """
        try:
            password = validated_data.pop('password', None)
            for attr, value in validated_data.items():
                setattr(instance, attr, value)
            if password:
                instance.password_hash = make_password(password)
            instance.save()
            return instance
        except Exception as e:
            raise

    def validate_website(self, value):
        """
        Ensure that the website URL starts with https:// and is a valid URL.
        """
        if value:
            validator = URLValidator(schemes=['https'])
            try:
                validator(value)
            except ValidationError:
                raise serializers.ValidationError("Website URL must be a valid HTTPS URL starting with 'https://'.")
        return value

    def validate_phone_number(self, value):
        try:
            if value:
                digits = [c for c in value if c.isdigit()]
                if len(digits) < 7:
                    raise serializers.ValidationError("Phone number must be at least 7 digits long.")
            return value
        except Exception as e:
            raise

    def validate_status(self, value):
        if self.instance is None:  # Creating a new instance
            if 'status' in self.initial_data:
                raise serializers.ValidationError("This field is read-only.")
        return value
    
    def validate(self, attrs):
        required_fields = ['owner', 'name', 'address', 'email']
        errors = {}
        if not self.instance:  # Only check required fields if creating a new instance
            for field in required_fields:
                if field not in attrs or not attrs[field]:
                    errors[field] = ["This field is required."]
        if errors:
            raise serializers.ValidationError(errors)
        return attrs



    def generate_unique_code(self, length=8):
        """
        Generate a short alphanumeric unique code.
        """
        characters = string.ascii_letters + string.digits
        while True:
            code = ''.join(choices(characters, k=length))
            if not AdoptionCenter.objects.filter(unique_code=code).exists():
                return code

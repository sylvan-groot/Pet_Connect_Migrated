from rest_framework import serializers
from pets.apiModels.models import Pet, PetImage
# from pets.minio_utils import upload_image, delete_image
from pets.azure_file_utils import upload_image, delete_image

from pets.serializer.PetImageSerializer import PetImageSerializer
import os
from django.db import transaction

class PetSerializer(serializers.ModelSerializer):
    # Nested image data
    images = PetImageSerializer(many=True, read_only=True)


    class Meta:
        model = Pet
        fields = '__all__'

    @transaction.atomic
    def create(self, validated_data):
        """
        Creates a Pet instance and uploads associated images to MinIO.
        This operation is wrapped in a transaction to ensure atomicity.
        """
        request = self.context.get('request')
        # Expecting multiple images in the request
        images = request.FILES.getlist('images')

        # Wrap the pet creation and image uploads in a transaction
        with transaction.atomic():
            pet = super().create(validated_data)

            for image in images:
                # Validate image file
                self.validate_image_file(image)

                try:
                    url = upload_image(image)
                    PetImage.objects.create(pet=pet, image_url=url)
                except Exception as e:
                    raise serializers.ValidationError(f"Image upload failed: {str(e)}")

        return pet

    def validate_age(self, value):
        if value is not None and value < 0:
            raise serializers.ValidationError('Age cannot be negative.')
        return value

    def validate_weight(self, value):
        if value is not None and value < 0:
            raise serializers.ValidationError('Weight cannot be negative.')
        return value

    def validate_image_file(self, image):
        """
        Validates the uploaded image file for size and extension.
        """
        # Allowed file extensions
        allowed_extensions = ['.jpg', '.jpeg', '.png']
        # Maximum file size in bytes (e.g., 5MB = 5 * 1024 * 1024 bytes)
        max_file_size = 5 * 1024 * 1024

        # Check file extension
        ext = os.path.splitext(image.name)[1].lower()
        if ext not in allowed_extensions:
            raise serializers.ValidationError(f"Invalid file extension '{ext}'. Allowed extensions are: {', '.join(allowed_extensions)}.")

        # Check file size
        if image.size > max_file_size:
            raise serializers.ValidationError(f"File size exceeds the limit of {max_file_size / (1024 * 1024)}MB.")
        
    @transaction.atomic
    def update(self, instance, validated_data):
        """
        Update a Pet instance, replacing old images if new ones are provided.
        Deletes old images from both the database and MinIO.

        """
        request = self.context.get('request')
        new_images = request.FILES.getlist('images')

        with transaction.atomic():
            # Update pet details
            for attr, value in validated_data.items():
                setattr(instance, attr, value)
            instance.save()

            # If new images are provided, delete old images and upload new ones
            if new_images:
                # Delete old images from the database and MinIO
                for pet_image in instance.images.all():
                    # Delete from MinIO
                    try:
                        delete_image(pet_image.image_url)
                    except Exception as e:
                        raise serializers.ValidationError(f"Error deleting image from MinIO: {str(e)}")

                    # Delete from the database
                    pet_image.delete()

                # Upload new images and save them in the database
                for image in new_images:
                    self.validate_image_file(image)
                    try:
                        url = upload_image(image)
                        PetImage.objects.create(pet=instance, image_url=url)
                    except Exception as e:
                        raise serializers.ValidationError(f"Image upload failed: {str(e)}")

        return instance
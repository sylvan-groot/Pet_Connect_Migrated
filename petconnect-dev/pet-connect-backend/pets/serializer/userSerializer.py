from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.hashers import check_password


class UserDataSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = '__all__'

    def create(self, validated_data):
        user = User(
            username=validated_data['username'],
            email=validated_data['email'],
        )
        user.set_password(validated_data['password'])
        user.save()
        return user

    def check_password(self, raw_password):
        return check_password(raw_password, self.instance.password)

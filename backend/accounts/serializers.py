from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from django.core.exceptions import ValidationError


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ['id', 'username', 'first_name', 'last_name', 'email']
        
class UserCreateSerializer(serializers.ModelSerializer):
    password_confirmation = serializers.CharField(
        required=True,
        write_only=True,
        trim_whitespace=False,
    )
    class Meta:
        model = get_user_model()
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'password', 'password_confirmation']
        extra_kwargs = {
            'id': {
                'read_only': True
            },
            'username': {
                'required': True,
                'allow_blank': False,
                'allow_null': False
            },
            'first_name': {
                'required': True,
                'allow_blank': False,
                'allow_null': False
            },
            'last_name': {
                'required': True,
                'allow_blank': False,
                'allow_null': False
            },
            'email': {
                'required': True,
                'allow_blank': False,
                'allow_null': False
            },
            'password': {
                'required': True,
                'write_only': True,
                'trim_whitespace': False,
                'allow_blank': False,
                'allow_null': False
            },
        }
        
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirmation']:
            raise serializers.ValidationError({"password_confirmation": ["The passwords must match."]})
        
        attrs.pop("password_confirmation")
        instancia = self.Meta.model(**attrs)
        try:
            validate_password(password=attrs['password'], user=instancia)
        except ValidationError as exc:
            raise serializers.ValidationError({
                "password": exc.messages
            }) from exc
        
        return super().validate(attrs)

    def create(self, validated_data):
        return self.Meta.model.objects.create_user(**validated_data)
        
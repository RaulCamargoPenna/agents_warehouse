from django.contrib.auth import get_user_model
from rest_framework.generics import CreateAPIView, RetrieveAPIView
from rest_framework.permissions import DjangoModelPermissions

from accounts.serializers import UserCreateSerializer, UserSerializer


class UserCreateView(CreateAPIView):
    queryset = get_user_model().objects.all()
    serializer_class = UserCreateSerializer
    permission_classes = (DjangoModelPermissions, )
    
class UserDetails(RetrieveAPIView):
    serializer_class = UserSerializer
    
    def get_object(self):
        user = self.request.user

        self.check_object_permissions(self.request, user)

        return user

        
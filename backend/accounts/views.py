from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import User
from .permissions import IsAdmin
from .serializers import MechanicCreateSerializer, UserSerializer


class MeView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)


class MechanicListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdmin]
    queryset = User.objects.filter(role=User.Role.MECHANIC).order_by("first_name")

    def get_serializer_class(self):
        return MechanicCreateSerializer if self.request.method == "POST" else UserSerializer

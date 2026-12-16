from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import InternshipRequest
from .serializers import InternshipRequestSerializer


class InternshipRequestListAPIView(APIView):
    """Explicit APIView implementation for listing and creating internship requests (Part 3)."""

    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get(self, request):
        requests = InternshipRequest.objects.select_related('student').prefetch_related('student__groups').all()
        serializer = InternshipRequestSerializer(requests, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = InternshipRequestSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(student=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

from rest_framework import generics, permissions

from .models import InternshipRequest
from .serializers import InternshipRequestSerializer


class InternshipRequestListCreateView(generics.ListCreateAPIView):
    """GET list of requests (optionally filtered by ?status=) and POST new request."""

    serializer_class = InternshipRequestSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """Filter internship requests by optional status query parameter (Challenge B)."""
        queryset = InternshipRequest.objects.select_related('student').prefetch_related('student__groups').all()
        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status__iexact=status_param.strip())
        return queryset

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET detail, PUT full update, PATCH partial update, DELETE item."""

    queryset = InternshipRequest.objects.select_related('student').prefetch_related('student__groups').all()
    serializer_class = InternshipRequestSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

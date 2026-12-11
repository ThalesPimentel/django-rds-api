import socket
from django.db import connection
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Item
from .serializers import ItemSerializer


@api_view(["GET"])
def health_check(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1;")
        db_status = "connected"
    except Exception as exc:
        return Response(
            {"status": "unhealthy", "db": str(exc), "host": socket.gethostname()},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    return Response(
        {
            "status": "healthy",
            "database": db_status,
            "host": socket.gethostname(),
        },
        status=status.HTTP_200_OK,
    )


@api_view(["GET", "POST"])
def item_list_create(request):
    if request.method == "GET":
        itens = Item.objects.all()
        serializer = ItemSerializer(itens, many=True)
        return Response(
            {
                "served_by": socket.gethostname(),
                "total": itens.count(),
                "items": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    if request.method == "POST":
        serializer = ItemSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {
                    "served_by": socket.gethostname(),
                    "item": serializer.data,
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
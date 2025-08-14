from django.shortcuts import render

# Create your views here.
from django.shortcuts import get_object_or_404, redirect
from rest_framework import generics
from .models import ShortURL
from .serializers import ShortURLSerializer
import qrcode
from django.http import HttpResponse
from io import BytesIO
from rest_framework.decorators import api_view
from rest_framework.response import Response

class ShortURLCreateView(generics.ListCreateAPIView):
    queryset = ShortURL.objects.all()
    serializer_class = ShortURLSerializer

    def get_serializer_context(self):
        return {"request": self.request}

def redirect_view(request, short_code):
    url = get_object_or_404(ShortURL, short_code=short_code)
    url.clicks += 1
    url.save()
    return redirect(url.original_url)

def qr_code_view(request, short_code):
    url = get_object_or_404(ShortURL, short_code=short_code)
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(url.original_url)
    qr.make(fit=True)
    img = qr.make_image(fill="black", back_color="white")

    buffer = BytesIO()
    img.save(buffer)
    buffer.seek(0)
    return HttpResponse(buffer.getvalue(), content_type="image/png")

@api_view(["POST"])
def track_click(request, short_code):
    url = get_object_or_404(ShortURL, short_code=short_code)
    url.clicks += 1
    url.save()
    return Response({"destination": url.original_url, "clicks": url.clicks})
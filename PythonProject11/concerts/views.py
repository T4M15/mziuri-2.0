from django.shortcuts import render

# Create your views here.
from django.db.models import F, Q
from django.shortcuts import get_object_or_404

from .helpers import MENU, page, render_concert, render_concerts, render_venues
from .models import Artist, Concert, Venue


def menu(request):
    links = "".join(f"<li><a href='/concerts/{url}'>{text}</a></li>" for url, text in MENU)
    return page("🎵 კონცერტები", f"<ul>{links}</ul>")


def all_concerts(request):
    concerts = Concert.objects.select_related("venue").prefetch_related("artists").all()
    return render_concerts("ყველა კონცერტი", concerts)


def concert_detail(request, slug):
    qs = Concert.objects.select_related("venue").prefetch_related("artists")
    concert = get_object_or_404(qs, slug=slug)
    return render_concert(concert)


def cheap(request):
    concerts = (
        Concert.objects.select_related("venue")
        .prefetch_related("artists")
        .filter(ticket_price__lte=30)
    )
    return render_concerts("იაფი ბილეთები", concerts)


def summer(request):
    concerts = (
        Concert.objects.select_related("venue")
        .prefetch_related("artists")
        .filter(date__range=("2026-06-01", "2026-08-31"))
    )
    return render_concerts("ზაფხული 2026", concerts)


def tbilisi_or_cheap(request):
    concerts = (
        Concert.objects.select_related("venue")
        .prefetch_related("artists")
        .filter(Q(venue__city="თბილისი") | Q(ticket_price__lte=25))
    )
    return render_concerts("თბილისი ან იაფი", concerts)


def jazz_outside_tbilisi(request):
    concerts = (
        Concert.objects.select_related("venue")
        .prefetch_related("artists")
        .filter(artists__genre=Artist.Genre.JAZZ)
        .exclude(venue__city="თბილისი")
        .distinct()
    )
    return render_concerts("ჯაზი თბილისის გარეთ", concerts)


def search(request):
    q = request.GET.get("q", "").strip()
    concerts = (
        Concert.objects.select_related("venue")
        .prefetch_related("artists")
        .filter(
            Q(title__icontains=q)
            | Q(artists__name__icontains=q)
            | Q(venue__name__icontains=q)
        )
        .distinct()
    )
    return render_concerts(f"ძებნა: {q}", concerts)


def sold_out(request):
    concerts = (
        Concert.objects.select_related("venue")
        .prefetch_related("artists")
        .filter(tickets_sold__gte=F("venue__capacity"))
    )
    return render_concerts("გაყიდულია", concerts)


def top_revenue(request):
    concerts = (
        Concert.objects.select_related("venue")
        .prefetch_related("artists")
        .annotate(revenue=F("ticket_price") * F("tickets_sold"))
        .order_by("-revenue")[:3]
    )
    return render_concerts("ყველაზე შემოსავლიანი", concerts)


def venues(request):
    venues = Venue.objects.prefetch_related("concerts").all()
    return render_venues(venues)
"""
Generate 60+ Mock Events for EventTicker
Run with: python manage.py shell < generate_events.py
"""

from accounts.models import User, HostProfile
from events.models import Event, Category
from django.utils import timezone
from datetime import timedelta
import random

print("\n" + "="*60)
print("🎪 GENERATING MOCK EVENTS")
print("="*60 + "\n")

# Step 1: Get or Create Host

print("Step 1: Setting up host accounts...")

# Create hosts if they don't exist
hosts_data = [
    {
        'email': 'events@musicworld.com',
        'username': 'musicworld',
        'first_name': 'Music',
        'last_name': 'World',
        'org': 'Music World Events',
        'org_type': 'COMPANY'
    },
    {
        'email': 'tech@conferences.com',
        'username': 'techconf',
        'first_name': 'Tech',
        'last_name': 'Conference',
        'org': 'Tech Conferences Inc',
        'org_type': 'COMPANY'
    },
    {
        'email': 'sports@arena.com',
        'username': 'sportsarena',
        'first_name': 'Sports',
        'last_name': 'Arena',
        'org': 'Sports Arena Management',
        'org_type': 'COMPANY'
    },
    {
        'email': 'food@festivals.com',
        'username': 'foodfest',
        'first_name': 'Food',
        'last_name': 'Festivals',
        'org': 'Food & Wine Festivals',
        'org_type': 'COMPANY'
    },
    {
        'email': 'art@gallery.com',
        'username': 'artgallery',
        'first_name': 'Art',
        'last_name': 'Gallery',
        'org': 'City Art Gallery',
        'org_type': 'NONPROFIT'
    },
]

hosts = []
for host_data in hosts_data:
    host, created = User.objects.get_or_create(
        email=host_data['email'],
        defaults={
            'username': host_data['username'],
            'first_name': host_data['first_name'],
            'last_name': host_data['last_name'],
            'role': 'HOST',
            'is_active': True,
            'is_email_verified': True
        }
    )
    if created:
        host.set_password('Host123!')
        host.save()
        HostProfile.objects.create(
            user=host,
            organization_name=host_data['org'],
            organization_type=host_data['org_type']
        )
        print(f"  ✅ Created host: {host_data['org']}")
    else:
        print(f"  ℹ️  Host exists: {host_data['org']}")
    
    hosts.append(host)


# Step 2: Create Categories

print("\nStep 2: Creating categories...")

categories_data = [
    {'name': 'Concerts & Music', 'icon': '🎵', 'slug': 'concerts-music'},
    {'name': 'Conferences', 'icon': '💼', 'slug': 'conferences'},
    {'name': 'Sports', 'icon': '🏟️', 'slug': 'sports'},
    {'name': 'Food & Drink', 'icon': '🍽️', 'slug': 'food-drink'},
    {'name': 'Art & Exhibitions', 'icon': '🎨', 'slug': 'art-exhibitions'},
    {'name': 'Workshops', 'icon': '🎓', 'slug': 'workshops'},
    {'name': 'Parties', 'icon': '🎉', 'slug': 'parties'},
    {'name': 'Theater & Comedy', 'icon': '🎭', 'slug': 'theater-comedy'},
]

categories = {}
for cat_data in categories_data:
    category, created = Category.objects.get_or_create(
        slug=cat_data['slug'],
        defaults={
            'name': cat_data['name'],
            'icon': cat_data['icon'],
            'is_active': True
        }
    )
    categories[cat_data['slug']] = category
    if created:
        print(f"  ✅ Created category: {cat_data['name']}")
    else:
        print(f"  ℹ️  Category exists: {cat_data['name']}")

# ===========================
# Step 3: Event Templates
# ===========================
print("\nStep 3: Generating events...")

events_data = [
    # CONCERTS & MUSIC (12 events)
    {
        'title': 'Summer Music Festival 2024',
        'category': 'concerts-music',
        'description': 'Three-day outdoor music festival featuring top artists across multiple genres. Food trucks, art installations, and camping available.',
        'city': 'Austin',
        'country': 'USA',
        'venue': 'Zilker Park',
        'capacity': 50000,
        'price': 299.00,
        'days_ahead': 45,
        'duration': 72,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Jazz Night at Blue Note',
        'category': 'concerts-music',
        'description': 'Intimate jazz performance featuring renowned saxophonist Marcus Johnson and his quartet.',
        'city': 'New York',
        'country': 'USA',
        'venue': 'Blue Note Jazz Club',
        'capacity': 300,
        'price': 65.00,
        'days_ahead': 7,
        'duration': 3,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Electronic Dance Music Festival',
        'category': 'concerts-music',
        'description': 'All-night EDM festival with world-class DJs, laser shows, and immersive visual experiences.',
        'city': 'Miami',
        'country': 'USA',
        'venue': 'Bayfront Park',
        'capacity': 30000,
        'price': 175.00,
        'days_ahead': 30,
        'duration': 12,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Classical Music Gala',
        'category': 'concerts-music',
        'description': 'Symphony orchestra performs timeless classics from Beethoven, Mozart, and Tchaikovsky.',
        'city': 'London',
        'country': 'UK',
        'venue': 'Royal Albert Hall',
        'capacity': 5000,
        'price': 85.00,
        'days_ahead': 21,
        'duration': 3,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Rock Legends Tour',
        'category': 'concerts-music',
        'description': 'Classic rock concert featuring legendary bands from the 70s and 80s.',
        'city': 'Los Angeles',
        'country': 'USA',
        'venue': 'Hollywood Bowl',
        'capacity': 17500,
        'price': 125.00,
        'days_ahead': 60,
        'duration': 4,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Hip Hop Block Party',
        'category': 'concerts-music',
        'description': 'Street festival celebrating hip hop culture with live performances, breakdancing, and graffiti art.',
        'city': 'Brooklyn',
        'country': 'USA',
        'venue': 'Prospect Park',
        'capacity': 15000,
        'price': 45.00,
        'days_ahead': 14,
        'duration': 8,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Country Music Jamboree',
        'category': 'concerts-music',
        'description': 'Country music festival with chart-topping artists and emerging talent.',
        'city': 'Nashville',
        'country': 'USA',
        'venue': 'Bridgestone Arena',
        'capacity': 20000,
        'price': 95.00,
        'days_ahead': 40,
        'duration': 5,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Indie Music Showcase',
        'category': 'concerts-music',
        'description': 'Discover new indie artists in an intimate venue setting. Five bands, one unforgettable night.',
        'city': 'Portland',
        'country': 'USA',
        'venue': 'Crystal Ballroom',
        'capacity': 1500,
        'price': 35.00,
        'days_ahead': 10,
        'duration': 4,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Virtual Concert Series: Global Artists',
        'category': 'concerts-music',
        'description': 'Live-streamed concerts from artists around the world. Watch from home with HD quality.',
        'city': 'Online',
        'country': 'Global',
        'venue': 'Virtual Stage',
        'capacity': 100000,
        'price': 25.00,
        'days_ahead': 5,
        'duration': 2,
        'type': 'VIRTUAL'
    },
    {
        'title': 'Latin Music Fiesta',
        'category': 'concerts-music',
        'description': 'Celebration of Latin music featuring salsa, reggaeton, and traditional folk performances.',
        'city': 'Miami',
        'country': 'USA',
        'venue': 'AmericanAirlines Arena',
        'capacity': 20000,
        'price': 75.00,
        'days_ahead': 25,
        'duration': 4,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Opera Under the Stars',
        'category': 'concerts-music',
        'description': 'Outdoor opera performance of La Traviata with full orchestra and professional cast.',
        'city': 'Sydney',
        'country': 'Australia',
        'venue': 'Sydney Opera House Forecourt',
        'capacity': 3000,
        'price': 120.00,
        'days_ahead': 50,
        'duration': 3,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Gospel Choir Concert',
        'category': 'concerts-music',
        'description': 'Uplifting gospel music performance featuring 100-voice choir and special guest soloists.',
        'city': 'Atlanta',
        'country': 'USA',
        'venue': 'Ebenezer Baptist Church',
        'capacity': 1000,
        'price': 0.00,
        'days_ahead': 12,
        'duration': 2,
        'type': 'PHYSICAL'
    },

    # CONFERENCES (10 events)
    {
        'title': 'Tech Summit 2024',
        'category': 'conferences',
        'description': 'Annual technology conference featuring keynotes from industry leaders, workshops on AI, blockchain, and cloud computing.',
        'city': 'San Francisco',
        'country': 'USA',
        'venue': 'Moscone Center',
        'capacity': 10000,
        'price': 599.00,
        'days_ahead': 90,
        'duration': 72,
        'type': 'HYBRID'
    },
    {
        'title': 'Digital Marketing Conference',
        'category': 'conferences',
        'description': 'Learn cutting-edge marketing strategies from industry experts. SEO, social media, and content marketing.',
        'city': 'Chicago',
        'country': 'USA',
        'venue': 'McCormick Place',
        'capacity': 5000,
        'price': 399.00,
        'days_ahead': 45,
        'duration': 48,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Healthcare Innovation Forum',
        'category': 'conferences',
        'description': 'Explore the future of healthcare technology, telemedicine, and patient care innovations.',
        'city': 'Boston',
        'country': 'USA',
        'venue': 'Boston Convention Center',
        'capacity': 3000,
        'price': 450.00,
        'days_ahead': 60,
        'duration': 48,
        'type': 'HYBRID'
    },
    {
        'title': 'StartUp Pitch Competition',
        'category': 'conferences',
        'description': 'Watch entrepreneurs pitch their innovative ideas to venture capitalists. Networking opportunities.',
        'city': 'Seattle',
        'country': 'USA',
        'venue': 'Seattle Conference Center',
        'capacity': 1000,
        'price': 150.00,
        'days_ahead': 30,
        'duration': 8,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Women in Tech Summit',
        'category': 'conferences',
        'description': 'Empowering women in technology through networking, mentorship, and inspiring keynotes.',
        'city': 'Austin',
        'country': 'USA',
        'venue': 'Austin Convention Center',
        'capacity': 2500,
        'price': 199.00,
        'days_ahead': 35,
        'duration': 24,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Climate Action Conference',
        'category': 'conferences',
        'description': 'Global leaders discuss sustainable solutions for climate change and environmental protection.',
        'city': 'Copenhagen',
        'country': 'Denmark',
        'venue': 'Bella Center',
        'capacity': 15000,
        'price': 0.00,
        'days_ahead': 120,
        'duration': 72,
        'type': 'HYBRID'
    },
    {
        'title': 'Blockchain & Crypto Summit',
        'category': 'conferences',
        'description': 'Deep dive into blockchain technology, cryptocurrency trends, and decentralized finance.',
        'city': 'Dubai',
        'country': 'UAE',
        'venue': 'Dubai World Trade Centre',
        'capacity': 8000,
        'price': 799.00,
        'days_ahead': 75,
        'duration': 48,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Education Technology Conference',
        'category': 'conferences',
        'description': 'Exploring digital learning tools, online education platforms, and future of EdTech.',
        'city': 'London',
        'country': 'UK',
        'venue': 'ExCeL London',
        'capacity': 6000,
        'price': 349.00,
        'days_ahead': 55,
        'duration': 48,
        'type': 'HYBRID'
    },
    {
        'title': 'Virtual Reality Developers Conference',
        'category': 'conferences',
        'description': 'VR and AR development techniques, tools, and future applications in gaming and enterprise.',
        'city': 'Los Angeles',
        'country': 'USA',
        'venue': 'LA Convention Center',
        'capacity': 4000,
        'price': 499.00,
        'days_ahead': 65,
        'duration': 48,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Cybersecurity Summit',
        'category': 'conferences',
        'description': 'Latest trends in cybersecurity, threat prevention, and data protection strategies.',
        'city': 'Washington DC',
        'country': 'USA',
        'venue': 'Walter E. Washington Convention Center',
        'capacity': 7000,
        'price': 549.00,
        'days_ahead': 80,
        'duration': 48,
        'type': 'HYBRID'
    },

    # SPORTS (10 events)
    {
        'title': 'City Marathon 2024',
        'category': 'sports',
        'description': '42km marathon through city streets. Full marathon, half marathon, and 10K options available.',
        'city': 'New York',
        'country': 'USA',
        'venue': 'Central Park Start',
        'capacity': 50000,
        'price': 125.00,
        'days_ahead': 90,
        'duration': 6,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Championship Basketball Game',
        'category': 'sports',
        'description': 'Professional basketball championship finals. Witness history in the making.',
        'city': 'Los Angeles',
        'country': 'USA',
        'venue': 'Staples Center',
        'capacity': 19000,
        'price': 250.00,
        'days_ahead': 15,
        'duration': 3,
        'type': 'PHYSICAL'
    },
    {
        'title': 'International Tennis Tournament',
        'category': 'sports',
        'description': 'Week-long professional tennis tournament featuring top-ranked players from around the world.',
        'city': 'Melbourne',
        'country': 'Australia',
        'venue': 'Rod Laver Arena',
        'capacity': 15000,
        'price': 180.00,
        'days_ahead': 120,
        'duration': 168,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Soccer Derby Match',
        'category': 'sports',
        'description': 'Local derby match between city rivals. Electric atmosphere guaranteed!',
        'city': 'Manchester',
        'country': 'UK',
        'venue': 'Old Trafford',
        'capacity': 75000,
        'price': 95.00,
        'days_ahead': 20,
        'duration': 2,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Triathlon Championship',
        'category': 'sports',
        'description': 'Olympic distance triathlon: 1.5km swim, 40km bike, 10km run. All skill levels welcome.',
        'city': 'San Diego',
        'country': 'USA',
        'venue': 'Mission Bay',
        'capacity': 3000,
        'price': 150.00,
        'days_ahead': 60,
        'duration': 5,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Boxing Championship Fight',
        'category': 'sports',
        'description': 'Heavyweight championship bout for the world title. Plus 5 exciting undercard fights.',
        'city': 'Las Vegas',
        'country': 'USA',
        'venue': 'MGM Grand Garden Arena',
        'capacity': 16800,
        'price': 350.00,
        'days_ahead': 45,
        'duration': 4,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Extreme Mountain Bike Race',
        'category': 'sports',
        'description': 'Downhill mountain biking competition through challenging terrain. Spectator viewing areas.',
        'city': 'Whistler',
        'country': 'Canada',
        'venue': 'Whistler Mountain',
        'capacity': 5000,
        'price': 45.00,
        'days_ahead': 50,
        'duration': 8,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Swimming Championships',
        'category': 'sports',
        'description': 'National swimming championships featuring Olympic athletes competing for titles.',
        'city': 'Sydney',
        'country': 'Australia',
        'venue': 'Sydney Olympic Park Aquatic Centre',
        'capacity': 10000,
        'price': 65.00,
        'days_ahead': 70,
        'duration': 48,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Golf Tournament Pro-Am',
        'category': 'sports',
        'description': 'Professional golf tournament with celebrity pro-am event. Meet the pros!',
        'city': 'Augusta',
        'country': 'USA',
        'venue': 'Augusta National Golf Club',
        'capacity': 40000,
        'price': 275.00,
        'days_ahead': 100,
        'duration': 96,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Volleyball Beach Tournament',
        'category': 'sports',
        'description': 'Professional beach volleyball tournament with music, food trucks, and beach party atmosphere.',
        'city': 'Rio de Janeiro',
        'country': 'Brazil',
        'venue': 'Copacabana Beach',
        'capacity': 12000,
        'price': 55.00,
        'days_ahead': 40,
        'duration': 48,
        'type': 'PHYSICAL'
    },

    # Continue with more categories...
    # FOOD & DRINK (8 events)
    {
        'title': 'Wine & Cheese Festival',
        'category': 'food-drink',
        'description': 'Sample wines from 50+ vineyards paired with artisan cheeses. Live music and seminars.',
        'city': 'Napa Valley',
        'country': 'USA',
        'venue': 'Napa Valley Expo',
        'capacity': 5000,
        'price': 85.00,
        'days_ahead': 30,
        'duration': 6,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Street Food Market',
        'category': 'food-drink',
        'description': 'Over 100 food vendors offering cuisines from around the world. Family-friendly event.',
        'city': 'Portland',
        'country': 'USA',
        'venue': 'Waterfront Park',
        'capacity': 20000,
        'price': 0.00,
        'days_ahead': 14,
        'duration': 12,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Craft Beer Festival',
        'category': 'food-drink',
        'description': 'Taste craft beers from 100+ breweries. Food pairings, brewing demos, and live entertainment.',
        'city': 'Denver',
        'country': 'USA',
        'venue': 'Civic Center Park',
        'capacity': 15000,
        'price': 65.00,
        'days_ahead': 45,
        'duration': 8,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Chocolate Festival',
        'category': 'food-drink',
        'description': 'Indulge in chocolate creations from master chocolatiers. Tastings, workshops, and demonstrations.',
        'city': 'Brussels',
        'country': 'Belgium',
        'venue': 'Grand Place',
        'capacity': 8000,
        'price': 35.00,
        'days_ahead': 25,
        'duration': 10,
        'type': 'PHYSICAL'
    },
    {
        'title': 'BBQ Championship',
        'category': 'food-drink',
        'description': 'BBQ competition and tasting event. Watch pitmasters compete and sample award-winning BBQ.',
        'city': 'Kansas City',
        'country': 'USA',
        'venue': 'American Royal Complex',
        'capacity': 12000,
        'price': 45.00,
        'days_ahead': 50,
        'duration': 48,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Vegan Food Festival',
        'category': 'food-drink',
        'description': 'Plant-based cuisine festival with cooking demos, nutrition talks, and delicious food vendors.',
        'city': 'Los Angeles',
        'country': 'USA',
        'venue': 'LA Memorial Coliseum',
        'capacity': 10000,
        'price': 25.00,
        'days_ahead': 20,
        'duration': 8,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Seafood Festival',
        'category': 'food-drink',
        'description': 'Fresh seafood celebration with oyster shucking, crab races, and ocean-to-table dining.',
        'city': 'Boston',
        'country': 'USA',
        'venue': 'Boston Harbor',
        'capacity': 25000,
        'price': 55.00,
        'days_ahead': 35,
        'duration': 12,
        'type': 'PHYSICAL'
    },
    {
        'title': 'International Food & Culture Fair',
        'category': 'food-drink',
        'description': 'Experience cuisines from 50+ countries with cultural performances and cooking demonstrations.',
        'city': 'Toronto',
        'country': 'Canada',
        'venue': 'Exhibition Place',
        'capacity': 30000,
        'price': 20.00,
        'days_ahead': 40,
        'duration': 72,
        'type': 'PHYSICAL'
    },

    # ART & EXHIBITIONS (8 events)
    {
        'title': 'Modern Art Exhibition',
        'category': 'art-exhibitions',
        'description': 'Contemporary art showcase featuring works from emerging and established artists.',
        'city': 'New York',
        'country': 'USA',
        'venue': 'MoMA',
        'capacity': 2000,
        'price': 35.00,
        'days_ahead': 7,
        'duration': 720,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Photography Festival',
        'category': 'art-exhibitions',
        'description': 'International photography exhibition with workshops, portfolio reviews, and gallery shows.',
        'city': 'Paris',
        'country': 'France',
        'venue': 'Grand Palais',
        'capacity': 5000,
        'price': 45.00,
        'days_ahead': 60,
        'duration': 96,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Street Art Festival',
        'category': 'art-exhibitions',
        'description': 'Live mural painting, graffiti demonstrations, and urban art installations throughout the city.',
        'city': 'Berlin',
        'country': 'Germany',
        'venue': 'East Side Gallery',
        'capacity': 15000,
        'price': 0.00,
        'days_ahead': 30,
        'duration': 72,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Sculpture Garden Opening',
        'category': 'art-exhibitions',
        'description': 'Grand opening of outdoor sculpture garden featuring international artists.',
        'city': 'Chicago',
        'country': 'USA',
        'venue': 'Millennium Park',
        'capacity': 3000,
        'price': 0.00,
        'days_ahead': 15,
        'duration': 4,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Digital Art & NFT Exhibition',
        'category': 'art-exhibitions',
        'description': 'Explore the intersection of art and technology. NFT showcases and digital installations.',
        'city': 'Miami',
        'country': 'USA',
        'venue': 'Pérez Art Museum',
        'capacity': 1500,
        'price': 50.00,
        'days_ahead': 45,
        'duration': 168,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Impressionist Masters Collection',
        'category': 'art-exhibitions',
        'description': 'Rare exhibition of Impressionist masterpieces from private collections around the world.',
        'city': 'London',
        'country': 'UK',
        'venue': 'National Gallery',
        'capacity': 2500,
        'price': 55.00,
        'days_ahead': 90,
        'duration': 2160,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Ceramics & Pottery Fair',
        'category': 'art-exhibitions',
        'description': 'Handcrafted ceramics and pottery from local and international artisans. Live demonstrations.',
        'city': 'Santa Fe',
        'country': 'USA',
        'venue': 'Santa Fe Convention Center',
        'capacity': 4000,
        'price': 25.00,
        'days_ahead': 20,
        'duration': 48,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Abstract Art Showcase',
        'category': 'art-exhibitions',
        'description': 'Bold and vibrant abstract art exhibition featuring contemporary abstract expressionism.',
        'city': 'Los Angeles',
        'country': 'USA',
        'venue': 'LACMA',
        'capacity': 1800,
        'price': 40.00,
        'days_ahead': 25,
        'duration': 1440,
        'type': 'PHYSICAL'
    },

    # WORKSHOPS (6 events)
    {
        'title': 'Creative Writing Workshop',
        'category': 'workshops',
        'description': 'Intensive writing workshop with published authors. Fiction, memoir, and poetry tracks.',
        'city': 'Seattle',
        'country': 'USA',
        'venue': 'Seattle Public Library',
        'capacity': 50,
        'price': 150.00,
        'days_ahead': 20,
        'duration': 16,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Photography Masterclass',
        'category': 'workshops',
        'description': 'Learn advanced photography techniques from professional photographers. Bring your camera!',
        'city': 'San Francisco',
        'country': 'USA',
        'venue': 'Photography Institute',
        'capacity': 30,
        'price': 199.00,
        'days_ahead': 15,
        'duration': 8,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Cooking Class: Italian Cuisine',
        'category': 'workshops',
        'description': 'Hands-on Italian cooking class. Make fresh pasta, sauces, and traditional desserts.',
        'city': 'Rome',
        'country': 'Italy',
        'venue': 'Culinary Institute',
        'capacity': 20,
        'price': 120.00,
        'days_ahead': 10,
        'duration': 4,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Web Development Bootcamp',
        'category': 'workshops',
        'description': 'Intensive coding bootcamp covering HTML, CSS, JavaScript, and React. For beginners.',
        'city': 'Austin',
        'country': 'USA',
        'venue': 'Tech Hub',
        'capacity': 40,
        'price': 499.00,
        'days_ahead': 30,
        'duration': 40,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Yoga & Meditation Retreat',
        'category': 'workshops',
        'description': 'Weekend wellness retreat with yoga sessions, meditation workshops, and healthy cuisine.',
        'city': 'Sedona',
        'country': 'USA',
        'venue': 'Desert Wellness Center',
        'capacity': 60,
        'price': 350.00,
        'days_ahead': 45,
        'duration': 48,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Business Leadership Training',
        'category': 'workshops',
        'description': 'Executive leadership development program. Team building, strategy, and management skills.',
        'city': 'Boston',
        'country': 'USA',
        'venue': 'Harvard Business School',
        'capacity': 100,
        'price': 799.00,
        'days_ahead': 60,
        'duration': 16,
        'type': 'HYBRID'
    },

    # PARTIES (4 events)
    {
        'title': 'New Year\'s Eve Gala',
        'category': 'parties',
        'description': 'Ring in the new year with dinner, dancing, champagne toast, and live entertainment.',
        'city': 'Las Vegas',
        'country': 'USA',
        'venue': 'Bellagio Ballroom',
        'capacity': 2000,
        'price': 250.00,
        'days_ahead': 150,
        'duration': 5,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Halloween Masquerade Ball',
        'category': 'parties',
        'description': 'Elegant masquerade ball with costume contest, DJ, and themed cocktails. 21+ event.',
        'city': 'New Orleans',
        'country': 'USA',
        'venue': 'French Quarter Ballroom',
        'capacity': 1000,
        'price': 85.00,
        'days_ahead': 90,
        'duration': 6,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Summer Rooftop Party',
        'category': 'parties',
        'description': 'Open-air rooftop party with skyline views, DJs, cocktails, and sunset vibes.',
        'city': 'Miami',
        'country': 'USA',
        'venue': 'Skybar',
        'capacity': 500,
        'price': 65.00,
        'days_ahead': 20,
        'duration': 6,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Silent Disco Beach Party',
        'category': 'parties',
        'description': 'Dance on the beach with wireless headphones. Three DJ channels, amazing sunset.',
        'city': 'San Diego',
        'country': 'USA',
        'venue': 'Pacific Beach',
        'capacity': 1500,
        'price': 35.00,
        'days_ahead': 25,
        'duration': 4,
        'type': 'PHYSICAL'
    },

    # THEATER & COMEDY (4 events)
    {
        'title': 'Broadway Musical: Hamilton',
        'category': 'theater-comedy',
        'description': 'Award-winning musical about the life of Alexander Hamilton. Limited engagement!',
        'city': 'New York',
        'country': 'USA',
        'venue': 'Richard Rodgers Theatre',
        'capacity': 1300,
        'price': 185.00,
        'days_ahead': 60,
        'duration': 3,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Stand-Up Comedy Night',
        'category': 'theater-comedy',
        'description': 'Lineup of hilarious comedians performing original material. 18+ event.',
        'city': 'Los Angeles',
        'country': 'USA',
        'venue': 'Comedy Store',
        'capacity': 450,
        'price': 45.00,
        'days_ahead': 7,
        'duration': 2,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Shakespeare in the Park',
        'category': 'theater-comedy',
        'description': 'Free outdoor performance of A Midsummer Night\'s Dream. Bring blankets and picnic!',
        'city': 'London',
        'country': 'UK',
        'venue': 'Regent\'s Park',
        'capacity': 1200,
        'price': 0.00,
        'days_ahead': 30,
        'duration': 2,
        'type': 'PHYSICAL'
    },
    {
        'title': 'Improv Comedy Show',
        'category': 'theater-comedy',
        'description': 'Hilarious improv comedy where everything is made up on the spot. Audience participation!',
        'city': 'Chicago',
        'country': 'USA',
        'venue': 'Second City',
        'capacity': 300,
        'price': 35.00,
        'days_ahead': 14,
        'duration': 2,
        'type': 'PHYSICAL'
    },
]

# ===========================
# Step 4: Create Events
# ===========================

cities = {
    'Austin': ['USA', 'Texas'],
    'New York': ['USA', 'New York'],
    'Miami': ['USA', 'Florida'],
    'London': ['UK', 'England'],
    'Los Angeles': ['USA', 'California'],
    'Brooklyn': ['USA', 'New York'],
    'Nashville': ['USA', 'Tennessee'],
    'Portland': ['USA', 'Oregon'],
    'Sydney': ['Australia', 'NSW'],
    'Atlanta': ['USA', 'Georgia'],
    'San Francisco': ['USA', 'California'],
    'Chicago': ['USA', 'Illinois'],
    'Boston': ['USA', 'Massachusetts'],
    'Seattle': ['USA', 'Washington'],
    'Copenhagen': ['Denmark', 'Copenhagen'],
    'Dubai': ['UAE', 'Dubai'],
    'Washington DC': ['USA', 'DC'],
    'Melbourne': ['Australia', 'Victoria'],
    'Manchester': ['UK', 'England'],
    'San Diego': ['USA', 'California'],
    'Las Vegas': ['USA', 'Nevada'],
    'Whistler': ['Canada', 'BC'],
    'Augusta': ['USA', 'Georgia'],
    'Rio de Janeiro': ['Brazil', 'RJ'],
    'Napa Valley': ['USA', 'California'],
    'Denver': ['USA', 'Colorado'],
    'Brussels': ['Belgium', 'Brussels'],
    'Kansas City': ['USA', 'Missouri'],
    'Toronto': ['Canada', 'Ontario'],
    'Paris': ['France', 'Île-de-France'],
    'Berlin': ['Germany', 'Berlin'],
    'Santa Fe': ['USA', 'New Mexico'],
    'Rome': ['Italy', 'Lazio'],
    'Sedona': ['USA', 'Arizona'],
    'New Orleans': ['USA', 'Louisiana'],
}

created_count = 0
skipped_count = 0

for event_data in events_data:
    # Calculate dates
    start_date = timezone.now() + timedelta(days=event_data['days_ahead'])
    end_date = start_date + timedelta(hours=event_data['duration'])
    
    # Get category
    category = categories.get(event_data['category'])
    
    # Random host
    host = random.choice(hosts)
    
    # Check if event already exists
    if Event.objects.filter(title=event_data['title']).exists():
        print(f"  ⏭️  Skipped: {event_data['title']} (already exists)")
        skipped_count += 1
        continue
    
    # Create event
    event = Event.objects.create(
        host=host,
        title=event_data['title'],
        description=event_data['description'],
        category=category,
        start_datetime=start_date,
        end_datetime=end_date,
        event_type=event_data['type'],
        venue_name=event_data['venue'],
        city=event_data['city'],
        country=event_data['country'],
        total_capacity=event_data['capacity'],
        tickets_available=event_data['capacity'],
        is_free=event_data['price'] == 0,
        min_price=event_data['price'],
        max_price=event_data['price'] * 2 if event_data['price'] > 0 else 0,
        status='PUBLISHED',
        is_featured=random.choice([True, False, False, False]),  # 25% featured
    )
    
    created_count += 1
    print(f"  ✅ Created: {event_data['title']}")

# ===========================
# Summary
# ===========================
print("\n" + "="*60)
print("📊 SUMMARY")
print("="*60)
print(f"✅ Events created: {created_count}")
print(f"⏭️  Events skipped: {skipped_count}")
print(f"📍 Total events in database: {Event.objects.count()}")
print("\nBreakdown by category:")
for cat_slug, cat in categories.items():
    count = Event.objects.filter(category=cat).count()
    print(f"  {cat.icon} {cat.name}: {count} events")

print("\n✨ Browse events at: http://localhost:8000/events/browse/")
print("="*60 + "\n")
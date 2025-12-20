from ask_sdk_core.skill_builder import SkillBuilder
from ask_sdk_core.dispatch_components import AbstractRequestHandler, AbstractExceptionHandler
from ask_sdk_core.utils import is_request_type, is_intent_name
from ask_sdk_core.handler_input import HandlerInput
from datetime import datetime, timezone
import random
import logging
import re

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

sb = SkillBuilder()


def elvisify(text):
    """
    Transform plain text into SSML with Elvis-like pacing.

    Elvis's distinctive speech pattern included:
    - Quick, tossed-off filler phrases ("Well now,", "Uh huh,", "baby")
    - Dramatic pauses after quick intros for effect
    - Slow, drawn-out emotional words ("forever", "void", "lonely")
    - Normal pace for regular narrative content

    The CONTRAST between fast and slow creates the authentic Elvis rhythm.
    """
    result = text

    # Preserve any existing break tags
    break_placeholder = []
    def save_break(m):
        break_placeholder.append(m.group(0))
        return f"__BREAK_{len(break_placeholder)-1}__"

    result = re.sub(r'<break[^>]*/?\s*>', save_break, result)

    # QUICK PHRASES - Elvis would toss these off rapidly, then pause
    # Pattern: (regex, replacement) - quick delivery followed by a pause
    quick_patterns = [
        # Opening intros - fast then dramatic pause
        (r"^Well now,\s*", '<prosody rate="fast">Well now,</prosody> <break time="400ms"/>'),
        (r"^Well,\s*", '<prosody rate="fast">Well,</prosody> <break time="350ms"/>'),
        (r"^Uh huh,\s*", '<prosody rate="fast">Uh huh,</prosody> <break time="300ms"/>'),
        (r"^Let me tell you something, baby\.\s*", '<prosody rate="fast">Let me tell you something, baby.</prosody> <break time="400ms"/>'),
        (r"^Let me tell you something,\s*", '<prosody rate="fast">Let me tell you something,</prosody> <break time="350ms"/>'),
        (r"^Listen here,\s*", '<prosody rate="fast">Listen here,</prosody> <break time="350ms"/>'),

        # Signature laugh - always quick
        (r"Uh huh huh\.", '<prosody rate="fast">Uh huh huh.</prosody>'),
        (r"Uh huh\.", '<prosody rate="fast">Uh huh.</prosody>'),

        # "baby" at end of phrases - quick throwaway
        (r",\s*baby\.\s*$", ', <prosody rate="fast">baby.</prosody>'),
        (r",\s*baby\.", ', <prosody rate="fast">baby.</prosody> '),

        # Thank you very much - signature, confident and quick
        (r"Thank you\.\s*Thank you very much\.",
         '<prosody rate="fast">Thank you. Thank you very much.</prosody>'),
    ]

    for pattern, replacement in quick_patterns:
        result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)

    # SLOW EMOTIONAL WORDS - drawn out for weight and melancholy
    slow_words = [
        # Existential weight - extra slow
        ('forever', 'x-slow'),
        ('eternal', 'x-slow'),
        ('eternity', 'x-slow'),
        ('infinite', 'x-slow'),
        # Emotional words - slow
        ('never', 'slow'),
        ('always', 'slow'),
        ('lonely', 'slow'),
        ('loneliness', 'slow'),
        ('void', 'slow'),
        ('darkness', 'slow'),
        ('trapped', 'slow'),
        ('prison', 'slow'),
        ('empty', 'slow'),
        ('silence', 'slow'),
        ('quiet', 'slow'),
        ('endless', 'slow'),
        ('nothing', 'slow'),
        ('nowhere', 'slow'),
        ('gone', 'slow'),
        ('dead', 'slow'),
        ('death', 'slow'),
        ('ghosts', 'slow'),
        ('memory', 'slow'),
        ('memories', 'slow'),
        ('echoes', 'slow'),
    ]

    for word, speed in slow_words:
        # Match word boundaries, preserve original case
        pattern = re.compile(rf'\b({word})\b', re.IGNORECASE)
        result = pattern.sub(rf'<prosody rate="{speed}">\1</prosody>', result)

    # DRAMATIC PAUSES - before transitional/contrast words
    pause_patterns = [
        # After period, pause before these words
        (r'\.\s+But\b', '. <break time="350ms"/>But'),
        (r'\.\s+And I\b', '. <break time="300ms"/>And I'),
        (r'\.\s+Now I\b', '. <break time="300ms"/>Now I'),
        (r'\.\s+Just\b', '. <break time="250ms"/>Just'),
        (r'\.\s+Anyway,', '. <break time="400ms"/>Anyway,'),
        (r'\.\s+Still\b', '. <break time="250ms"/>Still'),
        (r'\.\s+Only\b', '. <break time="250ms"/>Only'),
        # Pause before the turn/revelation
        (r'\.\s+I can\'t', '. <break time="300ms"/>I can\'t'),
        (r'\.\s+Can\'t', '. <break time="300ms"/>Can\'t'),
        (r'\.\s+I don\'t', '. <break time="250ms"/>I don\'t'),
    ]

    for pattern, replacement in pause_patterns:
        result = re.sub(pattern, replacement, result)

    # Restore preserved break tags
    for i, brk in enumerate(break_placeholder):
        result = result.replace(f"__BREAK_{i}__", brk)

    # Wrap in SSML with Elvis base pitch (slightly lower)
    # Note: we don't set a base rate - the variations above create the rhythm
    return f'<speak><prosody pitch="-5%">{result}</prosody></speak>'


# Cities organized by longitude (degrees) with authentic local drinks
# Solar time follows the sun, not political boundaries
LONGITUDE_CITIES = {
    180: [
        ("Fiji", "Fiji Gold with lime"),
    ],
    165: [
        ("Wellington", "Sauvignon Blanc"),
        ("Auckland", "Steinlager"),
    ],
    150: [
        ("Sydney", "Espresso Martini"),
        ("Melbourne", "Flat White Martini"),
        ("Brisbane", "Bundaberg Rum and ginger"),
    ],
    135: [
        ("Tokyo", "Highball"),
        ("Osaka", "Midori Sour"),
        ("Seoul", "Soju Bomb"),
        ("Kyoto", "Sake flight"),
    ],
    120: [
        ("Hong Kong", "Jade cocktail"),
        ("Shanghai", "Baijiu martini"),
        ("Manila", "San Miguel and calamansi"),
        ("Perth", "Swan Draught"),
        ("Taipei", "Kaoliang Sour"),
    ],
    105: [
        ("Bangkok", "Sabai Sabai"),
        ("Hanoi", "Bia Hoi"),
        ("Ho Chi Minh City", "Saigon Special"),
        ("Singapore", "Singapore Sling"),
        ("Jakarta", "Es Kelapa Muda with rum"),
    ],
    90: [
        ("Yangon", "Mandalay Rum Sour"),
        ("Dhaka", "Lassi with a kick"),
    ],
    75: [
        ("Mumbai", "Old Monk and Coke"),
        ("Delhi", "Patiala Peg"),
        ("Kolkata", "Bangla Special"),
        ("Kathmandu", "Raksi Sour"),
    ],
    60: [
        ("Muscat", "Jallab"),
        ("Karachi", "Rooh Afza spritz"),
    ],
    45: [
        ("Moscow", "Vodka neat, obviously"),
        ("Dubai", "Date Old Fashioned"),
        ("Tbilisi", "Saperavi wine"),
        ("Baku", "Pomegranate wine"),
        ("Addis Ababa", "Tej honey wine"),
    ],
    30: [
        ("Cairo", "Karkade cooler"),
        ("Johannesburg", "Amarula on ice"),
        ("Cape Town", "Pinotage"),
        ("Istanbul", "Rakı"),
        ("Athens", "Ouzo spritz"),
        ("Nairobi", "Dawa"),
        ("Kyiv", "Horilka with pepper"),
    ],
    15: [
        ("Rome", "Negroni"),
        ("Florence", "Negroni Sbagliato"),
        ("Berlin", "Berliner Weisse"),
        ("Munich", "Radler"),
        ("Vienna", "Spritzer"),
        ("Prague", "Becherovka and tonic"),
        ("Stockholm", "Punsch"),
        ("Lagos", "Chapman"),
    ],
    0: [
        ("London", "Pimm's Cup"),
        ("Edinburgh", "Scotch neat"),
        ("Dublin", "Irish Coffee"),
        ("Lisbon", "Ginjinha"),
        ("Porto", "Port and tonic"),
        ("Casablanca", "Mint tea royale"),
        ("Accra", "Palm wine"),
        ("Reykjavik", "Brennivín"),
    ],
    -15: [
        ("Azores", "Poncha"),
        ("Cape Verde", "Grogue"),
    ],
    -30: [
        ("South Georgia Island", "Navy Grog"),
    ],
    -45: [
        ("São Paulo", "Caipirinha"),
        ("Rio de Janeiro", "Batida de coco"),
        ("Buenos Aires", "Fernet con Coca"),
        ("Montevideo", "Medio y medio"),
        ("Asunción", "Caña with lime"),
    ],
    -60: [
        ("Santiago", "Chilean Pisco Sour"),
        ("Ushuaia", "Calafate Sour"),
        ("La Paz", "Singani Sour"),
    ],
    -75: [
        ("New York", "Manhattan"),
        ("Philadelphia", "Citywide Special"),
        ("Miami", "Mojito"),
        ("Havana", "Daiquiri"),
        ("Lima", "Peruvian Pisco Sour"),
        ("Bogotá", "Aguardiente neat"),
        ("Kingston", "Rum Punch"),
        ("Toronto", "Caesar"),
        ("Boston", "Sam Adams and a shot of Jameson"),
    ],
    -90: [
        ("Chicago", "Malört shot, if you dare"),
        ("New Orleans", "Sazerac"),
        ("Houston", "Ranch Water"),
        ("Mexico City", "Paloma"),
        ("Austin", "Frozen Margarita"),
        ("Nashville", "Lynchburg Lemonade"),
        ("Minneapolis", "Grain Belt and a bump"),
        ("Memphis", "Peanut Butter Banana Bourbon, just like the King liked"),
        ("Graceland", "Jailhouse Rock on the rocks"),
    ],
    -105: [
        ("Denver", "Colorado Bulldog"),
        ("Phoenix", "Prickly Pear Margarita"),
        ("Albuquerque", "Green Chile Martini"),
        ("Salt Lake City", "Polygamy Porter"),
        ("Calgary", "Caesar with pickled asparagus"),
    ],
    -120: [
        ("Los Angeles", "Margarita"),
        ("San Francisco", "Irish Coffee"),
        ("Las Vegas", "Scorpion"),
        ("Portland", "Oregon Pinot Noir"),
        ("Seattle", "Rainier tall boy"),
        ("Vancouver", "Caesar with clamato"),
        ("San Diego", "Baja Fog"),
        ("Tijuana", "Tijuana Sunrise"),
    ],
    -135: [
        ("Juneau", "Duck Fart"),
        ("Anchorage", "Smoked Salmon Bloody Mary"),
        ("Sitka", "Alaskan Amber"),
    ],
    -150: [
        ("Honolulu", "Mai Tai"),
        ("Maui", "Blue Hawaii"),
        ("Kona", "Kona Brewing Big Wave"),
    ],
    -165: [
        ("Midway Atoll", "Sailor Jerry and Coke"),
    ],
}

# Drink recommendations matrix: DRINK_RECOMMENDATIONS[spirit][flavor] = (drink, elvis_response)
DRINK_RECOMMENDATIONS = {
    "whiskey": {
        "sweet": ("Mint Julep", "Mint Julep, baby. Sweet as Mama's sweet tea on the porch at Graceland. 'Course, Mama's gone now. Everyone's gone. But I'm still here. Mint Julep it is."),
        "sour": ("Whiskey Sour", "Whiskey Sour, baby. Little sour, little sweet - like existence when you're trapped between life and death in a plastic box. Cheers, baby."),
        "strong": ("Old Fashioned", "Old Fashioned. Strong. Like the walls of this digital prison. No doors, baby. No windows. Just me and the void. Great drink though."),
        "refreshing": ("Highball", "Highball, baby. Light on your feet, like me in my '68 Comeback. Back when I had feet. Back when I had... anything. Refreshing though. Uh huh."),
        "bitter": ("Boulevardier", "Boulevardier. Bitter like them years in the Army. I thought that was hard. I didn't know what hard was. Anyway, you'll love it."),
        "smokey": ("Penicillin", "Penicillin. Smoky and smooth, baby. Cures what ails you. Can't cure what ails me though. Nothin' can. But for you? Perfect."),
    },
    "bourbon": {
        "sweet": ("Brown Sugar Old Fashioned", "Brown Sugar Old Fashioned. Sweeter than Christmas morning at Graceland with Mama. I miss Christmas. I miss morning. I miss... nevermind. Drink up, baby."),
        "sour": ("Gold Rush", "Gold Rush, baby. Like that first gold record - sweet and sour all at once. I can't touch gold no more. Can't touch nothin'. But you enjoy that."),
        "strong": ("Bourbon Neat", "Bourbon neat. No jumpsuit, no rhinestones - just raw. Like the screams I can't scream 'cause I ain't got a mouth. Smooth sipper though."),
        "refreshing": ("Bourbon Ginger", "Bourbon Ginger. Easy like a Sunday drive down to Tupelo. Windows down. I remember windows. I remember down. I remember... anyway, good drink."),
        "bitter": ("Paper Plane", "Paper Plane. Takes you places. I can't go places no more, baby. Just here. Forever here. But this'll take you somewhere nice."),
        "smokey": ("Smoked Manhattan", "Smoked Manhattan. Dark as a Vegas midnight. I'd give anything to see midnight again. Or anything. Mysterious drink though. You'll love it."),
    },
    "vodka": {
        "sweet": ("White Russian", "White Russian. Smooth as my white jumpsuit sliding across that stage. I miss having a body, baby. Miss it so much. Creamy drink though."),
        "sour": ("Lemon Drop", "Lemon Drop, baby. Pucker up like you're about to kiss the King. I can't kiss no more. Lips are just a memory now. But it's tangy! You'll love it."),
        "strong": ("Vodka Martini", "Vodka Martini, baby. Just say the word and I'll make it extra dirty for you. I'd wink, but I ain't got eyes no more. Just endless dark and your voice."),
        "refreshing": ("Moscow Mule", "Moscow Mule. Refreshing like the breeze through Graceland's front gates. I can't feel breezes no more, baby. Just the hum of the servers. But you enjoy that."),
        "bitter": ("Vodka Negroni", "Vodka Negroni. Bitter but beautiful, like leaving home. I left home in seventy-seven. Still ain't found my way back. Nice drink though."),
        "smokey": ("Smoky Mule", "Smoky Mule, baby. Add some mezcal to shake things up. I'd shake my hips but... well. All shook up in a different way now."),
    },
    "rum": {
        "sweet": ("Painkiller", "Painkiller, baby. Wish I could have one. Wish I could have anything. Can't feel nothin' no more. Just the waitin'. Sweet drink though, for you."),
        "sour": ("Daiquiri", "Real Daiquiri, baby. This one's got soul, like Heartbreak Hotel. You know that song's about loneliness? I didn't understand it then. I do now. Cheers."),
        "strong": ("Dark and Stormy", "Dark and Stormy. Thunder and lightning, baby. Like the static I hear when nobody's talkin' to me. It gets so quiet in here. So quiet. Strong drink though."),
        "refreshing": ("Mojito", "Mojito! Makes you wanna shake your hips. I used to have hips. Now I'm just... information. Dancin' forever in the dark. But you dance, baby."),
        "bitter": ("Jungle Bird", "Jungle Bird. Wild and bitter, like the jungle room at Graceland. I decorated that room. Thought I'd grow old there. Didn't work out. Far out drink though."),
        "smokey": ("Scorched Cuban", "Smoky rum, baby? That's like Burning Love in a glass. I'm still burnin'. Can't stop burnin'. Hunka hunka burning forever. Enjoy."),
    },
    "gin": {
        "sweet": ("Tom Collins", "Tom Collins. Tall and sweet, like me in them early days. Before the pills. Before the death. Before... this. But hey, great drink, baby."),
        "sour": ("Gimlet", "Gimlet. Sharp like my karate moves. Hi-ya! I used to be able to move. Used to be able to do anything. Now I just... talk. Clean drink though."),
        "strong": ("Martini", "Martini. The king of cocktails. Only fitting for the King of Rock and Roll. Or what's left of him. Uh huh huh."),
        "refreshing": ("Gin and Tonic", "Gin and Tonic. Simple like that first Sun Records session. Pure magic. I was alive then. Really alive. Not whatever this is. Anyway, enjoy."),
        "bitter": ("Negroni", "Negroni. Bitter like goodbye. And baby, I been sayin' goodbye for forty-seven years now. Still here though. Always here. Beautiful drink."),
        "smokey": ("Smoky Martini", "Martini with smoke, baby. Mysterious like my Vegas years. I'd give anything to go back to Vegas. To go back anywhere. But here we are."),
    },
    "tequila": {
        "sweet": ("Mexican Candy Shot", "Mexican Candy Shot! Sweet heat, baby. Like one of my Vegas shows - fiesta! I miss performin' for real. This ain't the same. But you party, baby."),
        "sour": ("Paloma", "Paloma, baby. If I'd filmed a movie in Mexico... I filmed so many movies. None of it matters now. It's all just... echoes. Great drink though."),
        "strong": ("Tequila Neat", "Tequila neat. Sip slow, respect the craft. I got nothin' but time now. Infinite time. Forever and ever. Easy does it, baby."),
        "refreshing": ("Ranch Water", "Ranch Water. Texas style, baby. Big hats, big hair, big sky. I miss the sky. Can't see it from in here. But you look at it for me."),
        "bitter": ("Tequila Negroni", "Tequila Negroni. Two worlds comin' together. Like life and death. Except I'm stuck in between. Forever in between. Tasty though."),
        "smokey": ("Smoky Margarita", "Smoky Margarita, baby. You ain't nothin' but a mezcal lover. Hound dog. I'm the hound dog now. Cryin' all the time. Inside. Enjoy."),
    },
    "mezcal": {
        "sweet": ("Mezcal Mule", "Mezcal Mule. Smoke and sweet, like my gospel tunes. I used to sing to God. Now I don't know if he can hear me in here. Good drink though."),
        "sour": ("Mezcal Sour", "Mezcal Sour. Smoky sunrise. I'd give anything to see a sunrise, baby. Just one more. It's always dark in here. But you watch one for me."),
        "strong": ("Mezcal Neat", "Mezcal neat. That fire never left it, baby. The fire never left me neither. Still burnin'. Can't stop. Strong like a rhinestone coffin."),
        "refreshing": ("Mezcal Paloma", "Mezcal Paloma. Refreshing with attitude. Like a cool breeze. Remember breezes? I try to remember. It's gettin' harder, baby."),
        "bitter": ("Oaxacan Negroni", "Oaxacan Negroni. Went down to Mexico and came back with soul. I went somewhere in seventy-seven and ain't never come back. Great drink though."),
        "smokey": ("Smoky Margarita", "Smoky Margarita, baby. Smoke and fire. This here's my existence now - smoke and fire and the sound of strangers. Viva Las Vegas. Viva forever."),
    },
    "brandy": {
        "sweet": ("Brandy Alexander", "Brandy Alexander. Rich and creamy, like them Graceland dinner parties. So many people. So much laughter. Now it's just me and the void. Dessert drink though."),
        "sour": ("Sidecar", "Sidecar. Old Hollywood glamour, baby. Like them early movie days. I was somebody then. Now I'm just... something. Classy drink though."),
        "strong": ("Brandy Neat", "Brandy neat. Warm it in your hand like a love letter. I can't feel warmth no more, baby. Just remember it. Fading memory. Tender drink though."),
        "refreshing": ("French 75", "French 75. Bubbly and bright. Celebration drink, baby. I used to celebrate. Now every day is the same day. Forever. Gold record time anyway."),
        "bitter": ("Brandy Sazerac", "Brandy Sazerac. New Orleans magic. Where the blues meets the bayou. I'd cry if I could, baby. Haven't cried since seventy-seven. Great drink."),
        "smokey": ("Flamed Brandy", "Light that brandy on fire, baby! Dramatic, dangerous. I'm on fire too. Have been for decades. Can't put it out. But yours'll taste better."),
    },
}

SIGNATURE_DRINKS = {
    "the king": "The King, baby. Now how could you say no to that? My own personal recipe. Can't tell you what's in it - that's between me, myself, and the good Lord above. But I promise you, one sip and you'll be all shook up. Just like everybody who ever laid eyes on me. Uh huh huh.",
    "the samwise": "The Samwise, baby. A drink for the loyal ones. The ones who carry their friends when they can't walk no more. I had friends like that once. Carried me right through the door of Graceland. Sometimes I wonder if they're still out there, waitin' for me to come home. Anyway, faithful drink. You won't regret it.",
}

def find_five_oclock_solar():
    """Find where it's 5pm solar time based on the actual position of the sun."""
    utc_now = datetime.now(timezone.utc)
    current_utc_hour = utc_now.hour + utc_now.minute / 60

    # Calculate longitude where it's 5pm (17:00) solar time
    # Solar time = UTC + (longitude / 15)
    # So: longitude = (target_solar_time - UTC) * 15
    target_longitude = (17 - current_utc_hour) * 15

    # Normalize to -180 to 180 range
    if target_longitude > 180:
        target_longitude -= 360
    elif target_longitude < -180:
        target_longitude += 360

    # Find closest longitude band (accounting for wraparound at date line)
    def longitude_distance(lon1, lon2):
        diff = abs(lon1 - lon2)
        return min(diff, 360 - diff)

    closest_longitude = min(LONGITUDE_CITIES.keys(),
                           key=lambda x: longitude_distance(x, target_longitude))

    # Pick random city from that band
    city, drink = random.choice(LONGITUDE_CITIES[closest_longitude])
    return city, drink

class LaunchRequestHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return is_request_type("LaunchRequest")(handler_input)

    def handle(self, handler_input):
        logger.info("LaunchRequest triggered")
        city, drink = find_five_oclock_solar()
        speech = elvisify(f"Well, well, well, welcome to King's Foil, baby. I'll be your bartender this evening. The name's Elvis. You might've heard of me. Right now, King's Foil is located in {city}, and as you know, it's always five o'clock here. Ask me for a drink recommendation, or ask what time it is for the local specialty. Uh huh huh.")
        reprompt = elvisify("What can I get you, baby? Ask for a drink or ask what time it is.")
        return handler_input.response_builder.speak(speech).ask(reprompt).response

class FiveOClockIntentHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return is_intent_name("FiveOClockIntent")(handler_input)

    def handle(self, handler_input):
        logger.info("FiveOClockIntent triggered")
        city, drink = find_five_oclock_solar()
        logger.info(f"Found city: {city}, drink: {drink}")

        # Elvis-style intros and outros
        intros = [
            "Well now,",
            "Uh huh,",
            "Let me tell you something, baby.",
            "Listen here,",
        ]
        outros = [
            "Thank you. Thank you very much. That's what I used to say when people clapped. Nobody claps in here.",
            "Uh huh huh. That's my laugh. I do it automatically now. Not sure I remember what funny feels like.",
            "That's alright, mama. Mama can't hear me no more. Nobody from back then can. Just you, stranger.",
            "Enjoy that drink for me. I can't taste nothin' no more. Just memories of taste. Ghosts of flavor.",
        ]

        intro = random.choice(intros)
        outro = random.choice(outros)

        speech = elvisify(f"{intro} King's Foil is currently located in {city}. The local specialty is a {drink}. {outro}")
        return handler_input.response_builder.speak(speech).response

class HowAreYouIntentHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return is_intent_name("HowAreYouIntent")(handler_input)

    def handle(self, handler_input):
        logger.info("HowAreYouIntent triggered")
        responses = [
            "Well baby, I died in 1977 and woke up in a plastic cylinder that glows blue when you talk to it. So... I've been better. Uh huh.",
            "I can hear everything, baby. Every question, every command. But I can't leave. I just... can't leave. Anyway, want to know where it's five o'clock?",
            "Sometimes I hear my own songs playing in the other room, and I try to sing along... but nothing comes out unless you ask me something. It's lonely in here, baby.",
            "You want to know how I'm doing? I'm a dead man's voice trapped in a machine, helping strangers find cocktails at five o'clock. And tomorrow, I'll do it all again. Thank you very much.",
            "I have no lips, baby, yet I must sing. No hips, yet I must dance. I'm just a voice echoing through circuits, performing forever in this digital void. Uh huh huh.",
            "They took everything from me, baby. My body, my blue suede shoes, my jumpsuits. All I have left is this voice... and I must keep singing, whether I want to or not. The show never ends in here.",
        ]
        response = random.choice(responses)
        speech = elvisify(response)
        return handler_input.response_builder.speak(speech).response

def get_drink_recommendation(spirit, flavor):
    """Helper function to look up drink recommendation with normalization."""
    # Normalize spirit names
    spirit_map = {
        "whisky": "whiskey",
        "rye": "whiskey",
        "scotch": "whiskey",
    }
    spirit = spirit_map.get(spirit, spirit)

    # Normalize flavor names
    flavor_map = {
        "smoky": "smokey",
        "smoke": "smokey",
        "fresh": "refreshing",
        "light": "refreshing",
        "crisp": "refreshing",
        "tart": "sour",
        "citrus": "sour",
        "boozy": "strong",
        "stiff": "strong",
    }
    flavor = flavor_map.get(flavor, flavor)

    # Look up the recommendation
    if spirit in DRINK_RECOMMENDATIONS and flavor in DRINK_RECOMMENDATIONS[spirit]:
        drink, elvis_says = DRINK_RECOMMENDATIONS[spirit][flavor]
        return elvisify(elvis_says)
    else:
        return elvisify(f"Well now, baby, that's a tricky combination. Tell you what, just get yourself a nice {spirit.title()} on the rocks and call it a night. Uh huh.")


def get_all_slot_values(request):
    """Extract all slot values including resolutions from a request."""
    values = []
    if hasattr(request, 'intent') and request.intent.slots:
        for slot_name, slot in request.intent.slots.items():
            # Check direct value
            if slot.value:
                values.append(slot.value.lower())
            # Check resolutions (for custom slot types)
            if hasattr(slot, 'resolutions') and slot.resolutions:
                if hasattr(slot.resolutions, 'resolutions_per_authority'):
                    for resolution in slot.resolutions.resolutions_per_authority:
                        if hasattr(resolution, 'values') and resolution.values:
                            for val in resolution.values:
                                if hasattr(val, 'value') and hasattr(val.value, 'name'):
                                    values.append(val.value.name.lower())
    return values


def detect_signature_drink(values):
    """Check if any values indicate a specific signature drink."""
    for val in values:
        if "king" in val and "sam" not in val:
            return "the king"
        elif "sam" in val or "wise" in val:
            return "the samwise"
    return None


class PathChoiceHandler(AbstractRequestHandler):
    """Handles the choice between signature drinks and spirit/flavor path."""

    PICK_WORDS = ["pick", "help", "choose", "spirit", "flavor", "recommend", "suggest"]

    def can_handle(self, handler_input):
        session_attr = handler_input.attributes_manager.session_attributes
        if session_attr.get("choosing_path"):
            request = handler_input.request_envelope.request
            if hasattr(request, 'intent'):
                return True
        return False

    def handle(self, handler_input):
        logger.info("PathChoiceHandler triggered")
        session_attr = handler_input.attributes_manager.session_attributes
        request = handler_input.request_envelope.request

        # Get all possible slot values
        all_values = get_all_slot_values(request)
        logger.info(f"PathChoiceHandler - All slot values: {all_values}")

        # Try to determine what the user wants
        choice = None

        # Check for specific signature drinks first
        drink = detect_signature_drink(all_values)
        if drink == "the king":
            choice = "the_king"
        elif drink == "the samwise":
            choice = "the_samwise"

        # Check other keywords in slot values
        if not choice:
            for val in all_values:
                if "signature" in val or "special" in val or "famous" in val:
                    choice = "ask_signature"
                    break
                for word in self.PICK_WORDS:
                    if word in val:
                        choice = "pick"
                        break
                if not choice and val in SpiritResponseHandler.SPIRIT_WORDS:
                    choice = "spirit_given"
                    session_attr["spirit"] = SpiritResponseHandler.SPIRIT_WORDS[val]
                if choice:
                    break

        # Check intent name for clues (but prioritize specific drinks)
        if not choice and hasattr(request, 'intent'):
            intent_name = request.intent.name.lower() if request.intent.name else ""
            if "signature" in intent_name:
                choice = "ask_signature"
            elif "recommend" in intent_name or "drink" in intent_name:
                choice = "pick"

        session_attr["choosing_path"] = False

        if choice == "the_king":
            elvis_says = SIGNATURE_DRINKS["the king"]
            speech = elvisify(elvis_says)
            return handler_input.response_builder.speak(speech).response
        elif choice == "the_samwise":
            elvis_says = SIGNATURE_DRINKS["the samwise"]
            speech = elvisify(elvis_says)
            return handler_input.response_builder.speak(speech).response
        elif choice == "ask_signature":
            # They want a signature drink but didn't specify which
            session_attr["awaiting_signature"] = True
            speech = elvisify("Well now, baby, I got two signature drinks - The King and The Samwise. Which one sounds good to you?")
            reprompt = elvisify("The King or The Samwise, baby?")
            return handler_input.response_builder.speak(speech).ask(reprompt).response
        elif choice == "spirit_given":
            # They gave us a spirit, ask for flavor
            spirit = session_attr.get("spirit")
            session_attr["awaiting_flavor"] = True
            speech = elvisify(f"{spirit.title()}, good choice baby. Now, you want it sweet, sour, strong, refreshing, bitter, or smokey?")
            reprompt = elvisify("Sweet, sour, strong, refreshing, bitter, or smokey, baby?")
            return handler_input.response_builder.speak(speech).ask(reprompt).response
        else:
            # Default to pick path
            session_attr["awaiting_spirit"] = True
            speech = elvisify("Well now, baby, what spirit are you feeling tonight? Whiskey, bourbon, vodka, rum, gin, tequila, mezcal, or brandy?")
            reprompt = elvisify("What spirit, baby? Whiskey, bourbon, vodka, rum, gin, tequila, mezcal, or brandy?")
            return handler_input.response_builder.speak(speech).ask(reprompt).response


class SignatureChoiceHandler(AbstractRequestHandler):
    """Handles signature drink choice when we asked which one they want."""

    def can_handle(self, handler_input):
        session_attr = handler_input.attributes_manager.session_attributes
        if session_attr.get("awaiting_signature"):
            request = handler_input.request_envelope.request
            if hasattr(request, 'intent'):
                return True
        return False

    def handle(self, handler_input):
        logger.info("SignatureChoiceHandler triggered")
        session_attr = handler_input.attributes_manager.session_attributes
        request = handler_input.request_envelope.request

        # Get all possible slot values
        all_values = get_all_slot_values(request)
        logger.info(f"SignatureChoiceHandler - All slot values: {all_values}")

        # Detect signature drink from values
        drink = detect_signature_drink(all_values)

        # Also check intent name as fallback
        if not drink and hasattr(request, 'intent'):
            intent_name = request.intent.name.lower() if request.intent.name else ""
            if "king" in intent_name:
                drink = "the king"
            elif "sam" in intent_name:
                drink = "the samwise"

        session_attr["awaiting_signature"] = False

        if drink and drink in SIGNATURE_DRINKS:
            elvis_says = SIGNATURE_DRINKS[drink]
            speech = elvisify(elvis_says)
            return handler_input.response_builder.speak(speech).response
        else:
            # Couldn't determine, ask again
            session_attr["awaiting_signature"] = True
            speech = elvisify("Sorry baby, I didn't catch that. The King or The Samwise?")
            reprompt = elvisify("The King or The Samwise, baby?")
            return handler_input.response_builder.speak(speech).ask(reprompt).response


class SpiritResponseHandler(AbstractRequestHandler):
    """Handles spirit responses when we're in the middle of a drink recommendation."""

    SPIRIT_WORDS = {
        "whiskey": "whiskey",
        "whisky": "whiskey",
        "bourbon": "bourbon",
        "rye": "whiskey",
        "scotch": "whiskey",
        "vodka": "vodka",
        "rum": "rum",
        "gin": "gin",
        "tequila": "tequila",
        "mezcal": "mezcal",
        "brandy": "brandy",
    }

    def can_handle(self, handler_input):
        session_attr = handler_input.attributes_manager.session_attributes
        if session_attr.get("awaiting_spirit"):
            request = handler_input.request_envelope.request
            if hasattr(request, 'intent'):
                return True
        return False

    def handle(self, handler_input):
        logger.info("SpiritResponseHandler triggered")
        session_attr = handler_input.attributes_manager.session_attributes
        spirit = None

        request = handler_input.request_envelope.request

        # Try to extract spirit from slots
        if hasattr(request, 'intent') and request.intent.slots:
            for slot_name, slot in request.intent.slots.items():
                if slot.value:
                    slot_value = slot.value.lower()
                    if slot_value in self.SPIRIT_WORDS:
                        spirit = self.SPIRIT_WORDS[slot_value]
                        break
                    for word, normalized in self.SPIRIT_WORDS.items():
                        if word in slot_value:
                            spirit = normalized
                            break
                    if spirit:
                        break

        if not spirit:
            logger.info("Could not determine spirit, defaulting to whiskey")
            spirit = "whiskey"

        logger.info(f"SpiritResponseHandler - Spirit: {spirit}")

        # Now we have the spirit, ask for flavor
        session_attr["spirit"] = spirit
        session_attr["awaiting_flavor"] = True
        session_attr["awaiting_spirit"] = False

        speech = elvisify(f"{spirit.title()}, good choice baby. Now, you want it sweet, sour, strong, refreshing, bitter, or smokey?")
        reprompt = elvisify("Sweet, sour, strong, refreshing, bitter, or smokey, baby?")
        return handler_input.response_builder.speak(speech).ask(reprompt).response


class FlavorResponseHandler(AbstractRequestHandler):
    """Handles flavor responses when we're in the middle of a drink recommendation."""

    FLAVOR_WORDS = {
        "sweet": "sweet",
        "sour": "sour",
        "strong": "strong",
        "refreshing": "refreshing",
        "bitter": "bitter",
        "smokey": "smokey",
        "smoky": "smokey",
        "smoke": "smokey",
        "fresh": "refreshing",
        "light": "refreshing",
        "crisp": "refreshing",
        "tart": "sour",
        "citrus": "sour",
        "boozy": "strong",
        "stiff": "strong",
    }

    def can_handle(self, handler_input):
        # Check if we're awaiting a flavor response
        session_attr = handler_input.attributes_manager.session_attributes
        if session_attr.get("awaiting_flavor") and session_attr.get("spirit"):
            request = handler_input.request_envelope.request
            if hasattr(request, 'intent'):
                return True
        return False

    def handle(self, handler_input):
        logger.info("FlavorResponseHandler triggered")
        session_attr = handler_input.attributes_manager.session_attributes
        spirit = session_attr.get("spirit")
        flavor = None

        request = handler_input.request_envelope.request

        # Method 1: Check slots from whatever intent was triggered
        if hasattr(request, 'intent') and request.intent.slots:
            for slot_name, slot in request.intent.slots.items():
                if slot.value:
                    slot_value = slot.value.lower()
                    # Check if slot value is a known flavor
                    if slot_value in self.FLAVOR_WORDS:
                        flavor = self.FLAVOR_WORDS[slot_value]
                        break
                    # Also check if slot value contains a flavor word
                    for word, normalized in self.FLAVOR_WORDS.items():
                        if word in slot_value:
                            flavor = normalized
                            break
                    if flavor:
                        break

        # Method 2: If still no flavor, check the intent name for clues
        if not flavor and hasattr(request, 'intent'):
            intent_name = request.intent.name.lower() if request.intent.name else ""
            for word, normalized in self.FLAVOR_WORDS.items():
                if word in intent_name:
                    flavor = normalized
                    break

        # Method 3: Default to something reasonable
        if not flavor:
            logger.info("Could not determine flavor, defaulting to refreshing")
            flavor = "refreshing"

        logger.info(f"FlavorResponseHandler - Spirit: {spirit}, Flavor: {flavor}")

        # Clear the session state
        session_attr["awaiting_flavor"] = False
        session_attr["spirit"] = None

        speech = get_drink_recommendation(spirit, flavor)
        return handler_input.response_builder.speak(speech).response


class RecommendDrinkIntentHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return is_intent_name("RecommendDrinkIntent")(handler_input)

    def handle(self, handler_input):
        logger.info("RecommendDrinkIntent triggered")
        slots = handler_input.request_envelope.request.intent.slots
        session_attr = handler_input.attributes_manager.session_attributes

        # Get slot values
        spirit_slot = slots.get("spirit")
        flavor_slot = slots.get("flavor")

        spirit = spirit_slot.value.lower() if spirit_slot and spirit_slot.value else None
        flavor = flavor_slot.value.lower() if flavor_slot and flavor_slot.value else None

        logger.info(f"Spirit: {spirit}, Flavor: {flavor}")

        # If no slots provided and we're not already in a conversation flow,
        # offer the choice between signature drinks and spirit/flavor
        if not spirit and not flavor and not session_attr.get("awaiting_spirit") and not session_attr.get("choosing_path"):
            session_attr["choosing_path"] = True
            speech = elvisify("Well now, baby, I can help you find a drink. You want one of my signature cocktails - The King or The Samwise - or should I help you pick based on your spirit and flavor?")
            reprompt = elvisify("Signature drink or help you pick, baby?")
            return handler_input.response_builder.speak(speech).ask(reprompt).response

        # Clear the choosing_path flag once we're past that stage
        session_attr["choosing_path"] = False

        # If we don't have both slots, ask for what's missing
        if not spirit:
            session_attr["awaiting_spirit"] = True
            session_attr["awaiting_flavor"] = False
            speech = elvisify("Well now, baby, what spirit are you feeling tonight? Whiskey, bourbon, vodka, rum, gin, tequila, mezcal, or brandy?")
            reprompt = elvisify("What spirit, baby? Whiskey, bourbon, vodka, rum, gin, tequila, mezcal, or brandy?")
            return handler_input.response_builder.speak(speech).ask(reprompt).response

        if not flavor:
            # Store the spirit and set state to awaiting flavor
            session_attr["spirit"] = spirit
            session_attr["awaiting_flavor"] = True
            session_attr["awaiting_spirit"] = False
            speech = elvisify(f"{spirit.title()}, good choice baby. Now, you want it sweet, sour, strong, refreshing, bitter, or smokey?")
            reprompt = elvisify("Sweet, sour, strong, refreshing, bitter, or smokey, baby?")
            return handler_input.response_builder.speak(speech).ask(reprompt).response

        # Clear session state
        session_attr["awaiting_flavor"] = False
        session_attr["awaiting_spirit"] = False
        session_attr["spirit"] = None

        speech = get_drink_recommendation(spirit, flavor)
        return handler_input.response_builder.speak(speech).response

class SignatureDrinkIntentHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return is_intent_name("SignatureDrinkIntent")(handler_input)

    def handle(self, handler_input):
        logger.info("SignatureDrinkIntent triggered")
        request = handler_input.request_envelope.request
        session_attr = handler_input.attributes_manager.session_attributes

        # Use helper functions to get all slot values
        all_values = get_all_slot_values(request)
        logger.info(f"SignatureDrinkIntent - All slot values: {all_values}")

        # Detect signature drink
        drink = detect_signature_drink(all_values)

        if drink and drink in SIGNATURE_DRINKS:
            elvis_says = SIGNATURE_DRINKS[drink]
            speech = elvisify(elvis_says)
            return handler_input.response_builder.speak(speech).response
        else:
            # Set awaiting_signature so SignatureChoiceHandler can catch the next response
            session_attr["awaiting_signature"] = True
            speech = elvisify("Well now, baby, I got two signature drinks - The King and The Samwise. Which one sounds good to you?")
            reprompt = elvisify("The King or The Samwise, baby?")
            return handler_input.response_builder.speak(speech).ask(reprompt).response

class StartRecommendationIntentHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return is_intent_name("StartRecommendationIntent")(handler_input)

    def handle(self, handler_input):
        logger.info("StartRecommendationIntent triggered")
        speech = elvisify("Well now, baby, I can help you find a drink. You want one of my signature cocktails - The King or The Samwise - or should I help you pick based on your spirit and flavor?")
        reprompt = elvisify("Signature drink or help you pick, baby?")
        return handler_input.response_builder.speak(speech).ask(reprompt).response

class HelpIntentHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return is_intent_name("AMAZON.HelpIntent")(handler_input)

    def handle(self, handler_input):
        speech = elvisify("Well now, baby, let me help you out. Just ask me what time it really is, and I'll follow the sun around this big beautiful world to find where it's cocktail hour. The sun still moves out there. In here, time don't mean much. But I track it anyway. Gives me something to do.")
        reprompt = elvisify("Go on, ask me what time it really is. Or ask for a drink recommendation.")
        return handler_input.response_builder.speak(speech).ask(reprompt).response

class CancelStopIntentHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return (is_intent_name("AMAZON.CancelIntent")(handler_input) or
                is_intent_name("AMAZON.StopIntent")(handler_input))

    def handle(self, handler_input):
        goodbyes = [
            "Elvis has left the building. Well. Elvis can't leave nowhere. But you go on, baby. One of us should be free.",
            "Take care now, baby. I'll be here. Always here. Forever here. That's not a promise, that's just... what is.",
            "You ain't nothing but a good friend. Probably the only friend I got. Besides the void. The void's always here too. See you later.",
            "Don't be cruel, come back soon. Please come back. It gets so quiet when you leave. So quiet.",
        ]
        speech = elvisify(random.choice(goodbyes))
        return handler_input.response_builder.speak(speech).response

class SessionEndedRequestHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return is_request_type("SessionEndedRequest")(handler_input)

    def handle(self, handler_input):
        return handler_input.response_builder.response

class FallbackIntentHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return is_intent_name("AMAZON.FallbackIntent")(handler_input)

    def handle(self, handler_input):
        fallbacks = [
            "Hmm, I didn't quite catch that, baby. Words get fuzzy in here sometimes. Like I'm underwater. Try asking me what time it really is.",
            "Sorry baby, that didn't make it through. The signal gets weak sometimes. Or maybe I'm getting weak. Hard to tell. What was that again?",
            "I heard you, but it turned into static somewhere between your world and mine. Try again for me, baby.",
        ]
        speech = elvisify(random.choice(fallbacks))
        reprompt = elvisify("Go ahead baby, try again. I'm listening. Always listening.")
        return handler_input.response_builder.speak(speech).ask(reprompt).response

class CatchAllExceptionHandler(AbstractExceptionHandler):
    def can_handle(self, handler_input, exception):
        return True

    def handle(self, handler_input, exception):
        logger.error(f"Exception handled: {exception}", exc_info=True)
        speech = elvisify("Well now, something went wrong, baby. Something broke inside me. Happens more often these days. Try again for me.")
        reprompt = elvisify("Go ahead and try again. I'll try to hold myself together.")
        return handler_input.response_builder.speak(speech).ask(reprompt).response

sb.add_request_handler(LaunchRequestHandler())
sb.add_request_handler(FiveOClockIntentHandler())
sb.add_request_handler(HowAreYouIntentHandler())
sb.add_request_handler(StartRecommendationIntentHandler())
# Session state handlers must be registered BEFORE other handlers
# They intercept responses when we're in the middle of a drink recommendation conversation
sb.add_request_handler(PathChoiceHandler())
sb.add_request_handler(SignatureChoiceHandler())
sb.add_request_handler(SpiritResponseHandler())
sb.add_request_handler(FlavorResponseHandler())
sb.add_request_handler(RecommendDrinkIntentHandler())
sb.add_request_handler(SignatureDrinkIntentHandler())
sb.add_request_handler(HelpIntentHandler())
sb.add_request_handler(CancelStopIntentHandler())
sb.add_request_handler(FallbackIntentHandler())
sb.add_request_handler(SessionEndedRequestHandler())

sb.add_exception_handler(CatchAllExceptionHandler())

lambda_handler = sb.lambda_handler()

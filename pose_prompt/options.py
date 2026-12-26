"""Choices shown in the node's dropdowns.

Each category maps a short label (what the dropdown shows) to the English
phrase that goes into the prompt. "her" is replaced by his/their according to
the selected gender, so write phrases with "her".

To add a choice, add one line to the matching dict.
"""

POSES = {
    "standing": "standing upright",
    "standing, hands on hips": "standing with hands on hips",
    "standing, arms crossed": "standing with arms crossed",
    "leaning on wall": "leaning against a wall",
    "walking": "walking forward",
    "running": "running",
    "jumping": "jumping in the air",
    "sitting on chair": "sitting on a chair",
    "sitting on floor": "sitting on the floor",
    "sitting cross-legged": "sitting cross-legged",
    "hugging knees": "sitting and hugging knees",
    "kneeling": "kneeling",
    "squatting": "squatting",
    "squat": "in a wide squat with toes pointed out",
    "tiptoe wide squat": "in a deep wide squat with knees spread far apart, heels lifted high off the floor, balancing on the balls of her feet on tiptoe",
    "lying on back": "lying on back",
    "lying on side": "lying on side",
    "lying on stomach": "lying on stomach",
    "waving": "waving one hand",
    "peace sign": "making a peace sign",
    "double peace": "making a double peace sign, holding up a V sign with both hands near her face",
    "heart hands": "making a heart shape with both hands in front of her chest, thumbs touching at the bottom and curved fingers meeting at the top",
    "arms raised": "raising both arms",
    "stretching": "stretching arms overhead",
    "muscle pose": "flexing both biceps in a bodybuilder's double-arm muscle pose",
    "chest out": "raising her upper body upright and puffing her chest out proudly, shoulders pulled back",
    "hands behind head": "with both hands tucked behind her head, the hands fully hidden behind her head and hair, elbows bent and pointing out to the sides",
    "on all fours": "on all fours on the floor, supporting herself on her hands and knees",
    "bending to the floor": "standing with her legs straight and bending forward at the waist, both palms flat on the floor in front of her feet",
    "hand on chin": "resting chin on hand",
    "looking back": "looking back over shoulder",
}

EXPRESSIONS = {
    "neutral": "with a neutral expression",
    "gentle smile": "smiling gently",
    "big smile": "with a big bright smile",
    "laughing": "laughing with mouth open",
    "grinning": "grinning mischievously",
    "angry": "with an angry scowl",
    "furious": "shouting in fury",
    "sad": "with a sad expression",
    "crying": "crying with tears on cheeks",
    "surprised": "with a surprised expression, eyes wide",
    "scared": "looking frightened",
    "embarrassed": "blushing with embarrassment",
    "pouting": "pouting",
    "thinking": "with a thoughtful expression",
    "sleepy": "looking sleepy, eyes half-closed",
    "confident": "with a confident smirk",
    "serious": "with a serious expression",
    "eyes closed": "with eyes closed, calm",
    "tongue": "sticking her tongue out",
    "eyes wide open": "with her eyes opened as wide as possible, eyelids stretched open, the whites visible all around the irises",
    "smitten leer": "leering with a goofy, lovestruck grin, cheeks flushed, eyes droopy and dreamy",
    "mouth wide open (tall)": "shouting with her mouth wide open, jaw dropped",
    "funny face": "making a ridiculous goofy face, sticking her tongue out to one side, one eye squeezed shut, nose scrunched up",
    "hyottoko": "twisting her puckered mouth far to one side of her face, one cheek puffed out, one eye shut tight and the other eye wide open",
    "octopus face": "puckering her lips far forward into a round tube like an octopus mouth, cheeks sucked in",
    "eyes rolled back": "with eyes rolled back, showing only the whites",
}

# Left and right are as seen on screen.
FACE_DIRECTIONS = {
    "facing camera": "looking directly at the camera",
    "turned slightly left": "her face turned slightly toward the left of the frame",
    "turned slightly right": "her face turned slightly toward the right of the frame",
    "profile left": "her face in profile, facing the left side of the frame",
    "profile right": "her face in profile, facing the right side of the frame",
    "looking up": "looking up",
    "looking down": "looking down",
    "head tilted": "her head tilted to one side",
    "looking away": "looking away from the camera",
    "facing away": "her face turned away from the camera and completely hidden, only the back of her head visible",
}

BODY_DIRECTIONS = {
    "front": "her body facing the camera",
    "three-quarter left": "her body angled three-quarters toward the left of the frame",
    "three-quarter right": "her body angled three-quarters toward the right of the frame",
    "side left": "her body in side view, facing the left side of the frame",
    "side right": "her body in side view, facing the right side of the frame",
    "back": "her back turned to the camera, seen from directly behind",
}

SHOTS = {
    "extreme close-up": "Extreme close-up",
    "close-up": "Close-up shot of the face",
    "bust shot": "Bust shot",
    "medium shot": "Medium shot",
    "cowboy shot": "Cowboy shot",
    "full body": "Full-length shot showing the whole body from head to toe, both feet inside the frame",
    "wide shot": "Wide full-length shot taken from a distance, showing the whole body from head to toe, "
                 "both feet inside the frame, with plenty of the surroundings visible",
}

# These open the prompt: said after the person, they lose to the details of
# the face and the picture gets cropped at the knees or waist.
FULL_LENGTH_SHOTS = (SHOTS["full body"], SHOTS["wide shot"])
FULL_LENGTH_REMINDER = "There is empty space above the head and below the feet"

ANGLES = {
    "eye level": "from eye level",
    "low angle": "from a low angle",
    "high angle": "from a high angle",
    "bird's-eye view": "from directly above",
    "worm's-eye view": "from ground level, looking up",
    "dutch angle": "with a tilted dutch angle",
    "over the shoulder": "from over the shoulder",
}

LIGHT_POSITIONS = {
    "front": "coming from the front",
    "left side": "coming from the left side of the frame",
    "right side": "coming from the right side of the frame",
    "front-left 45°": "coming from the front left of the frame at 45 degrees",
    "front-right 45°": "coming from the front right of the frame at 45 degrees",
    "backlight": "coming from behind the subject",
    "top": "coming from directly above",
    "bottom": "coming from below",
}

LIGHT_QUALITIES = {
    "soft": "Soft diffused light",
    "hard": "Hard light with sharp shadows",
    "dramatic": "Dramatic high-contrast light",
    "golden hour": "Warm golden-hour sunlight",
    "moonlight": "Cool blue moonlight",
    "neon": "Colorful neon light",
    "studio": "Bright studio light",
    "rim light": "Rim light outlining the silhouette",
}

GENDERS = {
    "woman": ("woman", "her"),
    "man": ("man", "his"),
    "girl": ("girl", "her"),
    "boy": ("boy", "his"),
    "person": ("person", "their"),
}

# Outfit phrases come after "wearing".
OUTFITS = {
    "casual": "a casual T-shirt and jeans",
    "hoodie": "a hoodie and sweatpants",
    "knit sweater": "a knit sweater",
    "leather jacket": "a leather jacket",
    "winter coat": "a long winter coat",
    "business suit": "a business suit",
    "blouse and skirt": "a blouse and a pencil skirt",
    "school uniform": "a school uniform",
    "sailor uniform": "a sailor-style school uniform",
    "summer dress": "a light summer dress",
    "evening gown": "an elegant evening gown",
    "kimono": "a traditional Japanese kimono",
    "yukata": "a summer yukata",
    "sportswear": "athletic sportswear",
    "lab coat": "a lab coat",
    "maid outfit": "a maid outfit",
    "swimsuit": "a swimsuit",
    "pajamas": "pajamas",
    "fantasy armor": "fantasy armor",
}

OUTFIT_COLORS = {
    "red": "red", "blue": "blue", "navy": "navy blue", "white": "white",
    "black": "black", "gray": "gray", "green": "green", "yellow": "yellow",
    "pink": "pink", "purple": "purple", "brown": "brown", "beige": "beige",
}

HAIR_LENGTHS = {
    "very short": "very short",
    "short": "short",
    "chin-length": "chin-length",
    "shoulder-length": "shoulder-length",
    "medium": "medium-length",
    "long": "long",
    "very long": "very long, waist-length",
}

HAIR_COLORS = {
    "black": "black",
    "dark brown": "dark brown",
    "brown": "brown",
    "light brown": "light brown",
    "blonde": "blonde",
    "platinum blonde": "platinum blonde",
    "red": "red",
    "auburn": "auburn",
    "silver": "silver",
    "white": "white",
    "gray": "gray",
    "pink": "pink",
    "blue": "blue",
    "purple": "purple",
    "green": "green",
}

# ("adj", word) goes before "hair"; ("after", phrase) goes after "hair".
HAIR_STYLES = {
    "straight": ("adj", "straight"),
    "wavy": ("adj", "wavy"),
    "curly": ("adj", "curly"),
    "messy": ("adj", "messy"),
    "ponytail": ("after", "tied in a ponytail"),
    "high ponytail": ("after", "tied in a high ponytail"),
    "side ponytail": ("after", "tied in a side ponytail"),
    "twin tails": ("after", "in twin tails"),
    "single braid": ("after", "in a single braid"),
    "twin braids": ("after", "in twin braids"),
    "bun": ("after", "tied up in a bun"),
    "double buns": ("after", "in double buns"),
    "half-up": ("after", "in a half-up style"),
    "bob cut": ("after", "in a bob cut"),
    "pixie cut": ("after", "in a pixie cut"),
    "hime cut": ("after", "in a hime cut with straight bangs"),
    "blunt bangs": ("after", "with blunt bangs"),
    "swept back": ("after", "swept back"),
}

MAKEUP = {
    "no makeup": "with a bare face and no makeup",
    "natural": "with natural, minimal makeup",
    "light": "with light makeup",
    "korean style": "with Korean-style dewy makeup",
    "glamorous": "with glamorous makeup",
    "heavy": "with heavy, bold makeup",
    "gyaru": "with gyaru-style makeup, heavy eyeliner and false eyelashes",
    "smoky eyes": "with smoky eye makeup",
    "cat-eye": "with winged cat-eye eyeliner",
    "red lipstick": "with bold red lipstick",
    "rosy cheeks": "with rosy pink blush on her cheeks",
    "gothic": "with dark gothic makeup",
    "stage makeup": "with dramatic stage makeup",
}

GLASSES = {
    "round frame": "wearing round-framed glasses",
    "thin metal frame": "wearing thin metal-framed glasses",
    "rimless": "wearing rimless glasses",
    "half-rim": "wearing half-rim glasses",
    "thick black frame": "wearing thick black-framed glasses",
    "square frame": "wearing square-framed glasses",
    "oval frame": "wearing oval-framed glasses",
    "cat-eye frame": "wearing cat-eye glasses",
    "red frame": "wearing red-framed glasses",
    "tortoiseshell": "wearing tortoiseshell glasses",
    "reading glasses": "wearing reading glasses perched low on her nose",
    "sunglasses": "wearing dark sunglasses",
}

AGES = {
    "20s": "in her twenties",
    "30s": "in her thirties",
    "40s": "in her forties",
    "50s": "in her fifties",
    "60s": "in her sixties",
}

# 1 (no tan) to 5 (very dark tan).
TANS = {
    "1 fair (no tan)": "with fair, untanned skin",
    "2 light tan": "with lightly sun-kissed skin",
    "3 medium tan": "with a healthy golden suntan",
    "4 deep tan": "with deeply tanned bronze skin",
    "4.5 dark tan": "with dark, heavily tanned brown skin",
    "5 very dark tan": "with very dark, heavily sun-tanned skin",
}

# Label -> adjective. It goes before the noun ("a Japanese woman") and is
# repeated at the end of the description so other details don't override it.
ETHNICITIES = {
    "Japanese": "Japanese",
    "Korean": "Korean",
    "Chinese": "Chinese",
    "Taiwanese": "Taiwanese",
    "Thai": "Thai",
    "Vietnamese": "Vietnamese",
    "Filipino": "Filipino",
    "Indonesian": "Indonesian",
    "Indian": "Indian",
    "East Asian": "East Asian",
    "Southeast Asian": "Southeast Asian",
    "South Asian": "South Asian",
    "Middle Eastern": "Middle Eastern",
    "Turkish": "Turkish",
    "African": "African",
    "African American": "African American",
    "White (Caucasian)": "Caucasian",
    "Northern European": "Northern European",
    "Eastern European": "Eastern European",
    "French": "French",
    "Italian": "Italian",
    "Spanish": "Spanish",
    "Russian": "Russian",
    "American": "American",
    "Latin American": "Latin American",
    "Brazilian": "Brazilian",
    "Mexican": "Mexican",
    "mixed race": "mixed-race",
}

EYE_COLORS = {
    "dark brown": "with rich dark brown irises",
    "light brown": "with warm light brown irises",
    "hazel": "with hazel irises",
    "amber": "with amber irises",
    "green": "with green irises",
    "blue": "with blue irises",
    "light blue": "with pale light blue irises",
    "gray": "with gray irises",
    "black": "with deep jet-black irises, so dark the pupils blend into them",
    "violet": "with violet irises",
    "red": "with red irises",
    "golden": "with golden yellow irises",
    "heterochromia": "with heterochromia, one blue iris and one brown iris",
}

# Label -> place with its preposition. Used as "Set <place>." after the people.
BACKGROUNDS = {
    "living room": "in a cozy living room with a sofa and a coffee table",
    "bedroom": "in a bedroom with a neatly made bed",
    "kids room": "in a colorful children's bedroom with toys and a small bed",
    "kitchen": "in a home kitchen with counters and cabinets",
    "bathroom": "in a clean bathroom with a mirror and white tiles",
    "Japanese home toilet": "in a small toilet room of a modern Japanese home, with a white toilet with a washlet seat and a tiny hand-wash basin",
    "Japanese home bathroom": "in the bathroom of a modern Japanese home, with a deep bathtub and a separate washing area with a shower and a small stool",
    "Japanese room (washitsu)": "in a traditional Japanese tatami room with shoji screens",
    "office": "in a modern office with desks and computers",
    "Japanese office": "in a modern Japanese office with rows of desks facing each other, computers and fluorescent ceiling lights",
    "classroom": "in a classroom with desks and a blackboard",
    "cafe": "in a cozy cafe with wooden tables",
    "restaurant": "in a restaurant dining room",
    "bar": "in a dimly lit bar with a counter and shelves of bottles",
    "izakaya": "in a lively Japanese izakaya with a wooden counter, paper lanterns and handwritten menus on the wall",
    "gym": "in a fitness gym with exercise machines",
    "photo studio (plain)": "in a photo studio with a plain seamless backdrop",
    "inside a car": "in the seat of a car, seen inside the car interior",
    "Japanese public restroom": "in a Japanese public restroom with tiled walls, a row of sinks and toilet stalls",
    "Japanese office restroom": "in a clean restroom of a modern Japanese office building, with a row of sinks and mirrors and toilet stalls",
    "city street": "on a busy city street",
    "park": "in a green park with trees and grass",
    "beach": "on a sandy beach with the ocean behind",
    "pool side": "by an outdoor swimming pool",
    "forest": "in a forest with tall trees",
    "mountain": "in the mountains",
    "flower field": "in a field full of flowers",
    "shrine / temple": "on the grounds of a Japanese shrine",
    "train station": "on a train station platform",
    "rooftop": "on a city rooftop with the skyline behind",
    "night city": "in a city at night with glowing neon lights",
}

# Label -> phrase on the person, after glasses.
SKIN_TEXTURES = {
    "natural": "with natural skin texture and visible pores",
    "detailed realistic": "with highly detailed realistic skin, fine pores and fine lines",
    "smooth (soft wrinkles)": "with smooth skin, her wrinkles softened and barely visible",
    "flawless": "with flawless, smooth, porcelain-like skin",
    "dewy glow": "with dewy, glowing skin",
    "matte": "with soft matte skin",
    "freckles": "with light freckles across her cheeks and nose",
    "sweaty": "with skin glistening with sweat",
}

# Label -> phrase. Added as the last sentence of the prompt.
QUALITIES = {
    "raw photo": "RAW photo, unedited, true-to-life colors",
    "8k resolution": "8k resolution, ultra detailed",
    "raw photo + 8k": "RAW photo, 8k resolution, ultra detailed, sharp focus",
    "high quality photo": "high quality professional photograph, sharp focus",
    "DSLR 50mm": "shot on a DSLR camera with a 50mm lens, shallow depth of field",
    "film photo": "35mm film photograph with natural film grain",
    "magazine": "editorial magazine photograph, professional retouching",
    "smartphone snapshot": "casual smartphone snapshot",
    "polaroid": "vintage Polaroid instant photo with a white frame, soft faded colors",
    "black and white": "black and white photograph, monochrome",
    "nostalgic": "nostalgic photo with warm faded colors and soft film grain",
    "1970s": "1970s vintage photograph, warm faded film colors, retro look",
    "1980s": "1980s photograph, slightly saturated film colors, retro 80s look",
}

# Label -> phrase on the person, after hair (before tan).
SKIN_COLORS = {
    "porcelain": "with porcelain-pale skin",
    "fair": "with fair skin",
    "light": "with light skin",
    "light beige": "with light beige skin",
    "warm beige": "with warm beige skin",
    "olive": "with olive skin",
    "medium": "with medium skin tone",
    "golden brown": "with golden brown skin",
    "brown": "with brown skin",
    "dark brown": "with dark brown skin",
    "deep": "with deep, very dark skin",
}

# For editing a loaded picture: also offers taking glasses off.
EDIT_GLASSES = {"no glasses (remove)": "without glasses", **GLASSES}

# Outfits offered for editing a loaded picture. It may show a real person, so
# swimwear is left out.
EDIT_OUTFITS = {label: text for label, text in OUTFITS.items() if label != "swimsuit"}

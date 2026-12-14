"""Builds data/topics.json from the starter lists below. Run once: python tools/build_topics.py
Each entry: "Hinglish title | concept key" (the key is what the no-repeat check compares)."""
import json, os

BANK = {
"science": """
Rainbow kaise banta hai? | rainbow formation
Aasmaan neela kyun hota hai? | sky blue color
Samundar ka paani khaara kyun hota hai? | sea water salty
Barf paani pe kyun tairti hai? | ice floats on water
Magnet kaise kaam karta hai? | magnet magnetism
Bijli pehle dikhti hai, baadal ki awaaz baad mein kyun? | lightning before thunder
Sabun gandagi kaise saaf karta hai? | soap cleaning
Pyaaz kaatne pe aansu kyun aate hain? | onion tears
Fridge cheezein thandi kaise karta hai? | refrigerator cooling
Metal chhoone pe zyada thanda kyun lagta hai? | metal feels cold
Sheesha (mirror) ulti image kyun dikhata hai? | mirror reflection
Patte hare kyun hote hain? | leaves green chlorophyll
Baadal kaise bante hain? | cloud formation
Bulbule hamesha gol kyun hote hain? | bubbles round
Echo (goonj) kaise banti hai? | echo sound reflection
Sunset ke time aasmaan laal kyun hota hai? | sunset red sky
Kabhi kabhi current ka halka jhatka kyun lagta hai? | static electricity
Pressure cooker khaana jaldi kaise pakata hai? | pressure cooker
Lohe ki bhaari naav doobti kyun nahi? | boat floats buoyancy
Thermometer temperature kaise naapta hai? | thermometer
Popcorn phoot kyun jaata hai? | popcorn popping
Loha jang (rust) kyun pakadta hai? | rusting iron
Hot air balloon upar kaise udta hai? | hot air rises balloon
Namak se barf jaldi kyun pighalti hai? | salt melts ice
Awaaz deewar ke paar kaise sunai deti hai? | sound travels through solids
Pahadon pe paani kam temperature pe kyun ubalta hai? | boiling point altitude
Subah ghaas pe os (dew) kahan se aati hai? | dew formation
Aag ko jalne ke liye oxygen kyun chahiye? | fire needs oxygen
Glow stick andhere mein kaise chamakti hai? | glow stick chemiluminescence
Paani mein chammach tedhi kyun dikhti hai? | refraction spoon in water
""",
"money": """
Paise ki kahani: barter se UPI tak | history of money
Mehngai (inflation) kya hoti hai? | inflation
Bank paise kaise kamate hain? | how banks earn
Compound interest ka jaadu kya hai? | compound interest
UPI se paisa ek second mein kaise pahunchta hai? | upi payment working
Sarkar unlimited note kyun nahi chhaap sakti? | printing unlimited money
Credit score kya hota hai? | credit score
GST kya hai, simple bhasha mein | gst basics
Share (stock) kya hota hai? | stock share
Mutual fund kya hota hai? | mutual fund
EMI kaise calculate hoti hai? | emi loan instalment
ATM se paisa kaise nikalta hai? | atm working
RBI kya kaam karta hai? | rbi role
SIP kya hai aur kaise kaam karta hai? | sip investment
Rupee aur dollar ka rate kaise tay hota hai? | exchange rate rupee dollar
Insurance kaise kaam karta hai? | insurance
Sona (gold) itna keemti kyun hai? | gold value
Fixed deposit (FD) kya hota hai? | fixed deposit
Credit card kaise kaam karta hai? | credit card
Cheque kaise kaam karta hai? | cheque
Daam 99 pe kyun khatam hote hain? | price ending 99
Cryptocurrency kya hai, simple mein | cryptocurrency basics
₹ ka symbol kaise bana? | rupee symbol origin
Emergency fund kya hota hai aur kyun zaroori hai? | emergency fund
Dividend kya hota hai? | dividend
Rule of 72: paisa double kab hoga? | rule of 72
Needs vs wants: paise bachane ka pehla rule | needs vs wants
Nakli note kaise pehchane jaate hain? | counterfeit note security features
Loan mein collateral kya hota hai? | loan collateral
Shopping mall mein 'Buy 1 Get 1' ka trick | buy one get one pricing
""",
"history": """
Zero (shunya) ki khoj kaise hui? | invention of zero
Chess ka janam Bharat mein kaise hua? | chess origin chaturanga
Taj Mahal kaise bana? | taj mahal construction
Pyramids kaise banaye gaye? | pyramids construction
Printing press ne duniya kaise badli? | printing press
Sindhu ghaati ke shehron ka drainage system | indus valley drainage
Nalanda University ki kahani | nalanda university
Hafte mein 7 din hi kyun hote hain? | seven day week
Din mein 24 ghante kyun hote hain? | 24 hours day
Bharat ki pehli train kab chali? | first train india 1853
PIN code kab aur kyun shuru hua? | pin code system india
Delhi ka Iron Pillar jang kyun nahi pakadta? | iron pillar rust free
Olympics ki shuruaat kaise hui? | olympics origin
Alexandria ki mashhoor library ki kahani | library of alexandria
Silk Road kya tha? | silk road
Purane zamane mein log time kaise dekhte the? | sundial ancient timekeeping
Pahiye (wheel) ki khoj ne kya badla? | invention of wheel
Ashok Stambh ke sher kya kehte hain? | ashoka lion capital emblem
Cricket Bharat kaise pahuncha? | cricket in india history
1, 2, 3... humare number kahan se aaye? | hindu arabic numerals
Telephone ki khoj kaise hui? | invention of telephone
Bulb ki khoj ki asli kahani | invention of light bulb
Pehla hawai jahaz kaise uda? | wright brothers first flight
Mohenjo-daro ka Great Bath | mohenjo daro great bath
Ajanta ki gufaon ki paintings | ajanta caves paintings
Konark Sun Temple ke pahiye ghadi kaise hain? | konark wheel sundial
Great Wall of China kyun bani? | great wall of china
Pehla computer kaisa tha? | first computer history
Ghadi (clock) ki khoj kaise hui? | invention of mechanical clock
Postcard aur Indian Post ki kahani | india post history
""",
"technology": """
Internet kaise kaam karta hai? | internet working
WiFi bina taar ke kaise chalta hai? | wifi working
GPS ko humari location kaise pata chalti hai? | gps location
Touch screen ungli kaise pehchanti hai? | touch screen
Phone camera photo kaise kheenchta hai? | phone camera sensor
AI (Artificial Intelligence) kya hai? | artificial intelligence basics
QR code kaise kaam karta hai? | qr code
Email ek second mein kaise pahunchta hai? | email delivery
Battery charge kaise hoti hai? | battery charging
Cloud storage kya hota hai? | cloud storage
Bluetooth kaise kaam karta hai? | bluetooth
Phone garam kyun ho jaata hai? | phone heating
5G kya hai aur 4G se kaise alag hai? | 5g network
Microwave khaana kaise garam karta hai? | microwave oven heating
Solar panel bijli kaise banata hai? | solar panel
Electric car kaise chalti hai? | electric car
Computer sirf 0 aur 1 mein kaise sochta hai? | binary computer
OTP kaise kaam karta hai? | otp one time password
Barcode kaise kaam karta hai? | barcode
Google search itna fast kaise hai? | search engine working
Pixel kya hota hai? | pixel screen
Noise cancelling earphones kaise kaam karte hain? | noise cancelling
Fingerprint sensor kaise kaam karta hai? | fingerprint sensor
YouTube aapko videos kaise suggest karta hai? | recommendation algorithm
Chatbot AI jawab kaise likhta hai? | large language model chatbot
Computer virus kya hota hai? | computer virus malware
Smartwatch steps kaise ginti hai? | step counter accelerometer
LED bulb kaise roshni deta hai? | led light
Speaker awaaz kaise banata hai? | speaker sound
Password ko hackers se kaise bachaya jaata hai? | password hashing security
""",
"human_body": """
Ubaasi (yawn) kyun aati hai? | yawning
Hichki kyun aati hai? | hiccups
Hum sote kyun hain? | why we sleep
Sapne kyun aate hain? | dreams
Dil (heart) khoon kaise pump karta hai? | heart pumping
Khoon laal kyun hota hai? | blood red color
Aankhein rang kaise dekhti hain? | color vision
Kaan balance kaise sambhalte hain? | ear balance
Paseena kyun aata hai? | sweating
Rongte (goosebumps) kyun khade hote hain? | goosebumps
Paani mein ungliyan sikud kyun jaati hain? | wrinkly fingers water
Jeebh swaad kaise pehchanti hai? | taste buds
Chheenk kyun aati hai? | sneezing
Exercise se muscles kaise badhte hain? | muscle growth
Toota haddi khud kaise judti hai? | bone healing
Pet mein gudgud kyun hoti hai? | stomach growling
Dimaag cheezein yaad kaise rakhta hai? | memory brain
Ice cream se 'brain freeze' kyun hota hai? | brain freeze
Hum saans kaise lete hain? | breathing lungs
Humare shareer mein 206 haddiyan kyun? | 206 bones skeleton
Hum palak kyun jhapakte hain? | blinking
Baal safed kyun hote hain? | grey hair
Naakhun kaise badhte hain? | nail growth
Har insaan ki fingerprint alag kyun hai? | unique fingerprints
Shareer 37°C pe kaise tika rehta hai? | body temperature regulation
Gudgudi (tickle) kyun hoti hai? | tickling
Pyaas kyun lagti hai? | thirst
Thand mein kaanpte kyun hain? | shivering cold
Kidney khoon kaise saaf karti hai? | kidney filtering
Aankh mein aansu kyun aate hain? | tears purpose
""",
"space": """
Chaand ka shape kyun badalta hai? | moon phases
Taare timtimaate kyun hain? | stars twinkle
Grahan (eclipse) kaise lagta hai? | eclipse
Grah (planets) gol kyun hote hain? | planets round
Black hole kya hota hai? | black hole
Suraj ki roshni humein 8 minute baad kyun milti hai? | sunlight 8 minutes
Mangal (Mars) laal kyun hai? | mars red
Rocket space tak kaise jaata hai? | rocket launch
Chandrayaan-3 chaand pe kaise utra? | chandrayaan 3 landing
Astronaut space mein tairte kyun hain? | astronauts float microgravity
Tootta tara (shooting star) kya hota hai? | shooting star meteor
Shani (Saturn) ke chhalle kis cheez ke bane hain? | saturn rings
Shukra (Venus) pe ek din saal se lamba kyun? | venus day longer than year
Chaand ka ek hi hissa kyun dikhta hai? | moon same side tidal locking
Milky Way kya hai? | milky way galaxy
Suraj itna garam kaise jalta hai? | sun nuclear fusion
Light year kya hota hai? | light year
Mausam (seasons) kyun badalte hain? | seasons earth tilt
Samundar mein jwaar-bhata (tides) kyun aata hai? | tides moon
International Space Station kya hai? | international space station
Mangalyaan ki kahani | mangalyaan mars orbiter mission
Comet (dhoomketu) ki poonch kyun hoti hai? | comet tail
Pluto ab grah kyun nahi hai? | pluto dwarf planet
Satellite gir kyun nahi jaata? | satellite orbit
Jupiter ka Great Red Spot kya hai? | jupiter great red spot
Aurora (northern lights) kaise banti hai? | aurora northern lights
Aditya-L1 suraj ko kaise study karta hai? | aditya l1
Space mein awaaz kyun nahi hoti? | no sound in space
Asteroid aur comet mein kya farak hai? | asteroid vs comet
Raat mein aasmaan kaala kyun hota hai? | dark night sky
""",
"nature": """
Billi ghurghur (purr) kyun karti hai? | cat purring
Pakshi hazaaron km migrate kaise karte hain? | bird migration
Zebra pe dhaariyan kyun hoti hain? | zebra stripes
Machhli paani mein saans kaise leti hai? | fish gills breathing
Madhumakhi shahad kaise banati hai? | bees make honey
Girgit rang kaise badalta hai? | chameleon color change
Haathi ke kaan itne bade kyun? | elephant ears cooling
Paudhe paani upar tak kaise kheenchte hain? | plants transport water
Ullu raat mein kaise dekhta hai? | owl night vision
Makdi ka jaala itna mazboot kyun? | spider silk strength
Jugnu kaise chamakta hai? | firefly glow
Bhookamp (earthquake) kyun aata hai? | earthquake
Jwalamukhi (volcano) kaise phatta hai? | volcano eruption
Bharat mein monsoon kaise aata hai? | monsoon india
Nadiyan kaise banti hain? | river formation
Oont ke kubad mein kya hota hai? | camel hump
Penguin barf mein garam kaise rehte hain? | penguins stay warm
Saanp kenchuli kyun chhodta hai? | snake shedding skin
Beej se paudha kaise ugta hai? | seed germination
Kutte itna achha soongh kaise lete hain? | dog sense of smell
Cheentiyan raasta kaise dhoondhti hain? | ants pheromone trails
Ped ke tane mein chhalle (rings) kyun hote hain? | tree rings age
Coral reef kya hota hai? | coral reef
Patte peele hokar kyun girte hain? | leaves fall autumn
Tsunami kaise banti hai? | tsunami
Mor ke pankh itne chamakdar kyun? | peacock feather colors
Octopus ke 3 dil kyun hote hain? | octopus three hearts
Registaan (desert) kaise bante hain? | desert formation
Chamgadad andhere mein kaise dekhta hai? | bats echolocation
Kamal ka patta geela kyun nahi hota? | lotus effect water repellent
""",
"everyday": """
Pencil mein 'lead' nahi, phir kya hai? | pencil graphite
Kaanch (glass) kaise banta hai? | glass making
Kaagaz kaise banta hai? | paper making process
Chocolate kaise banti hai? | chocolate making
Duniya mein alag-alag time zone kyun hain? | time zones
Traffic light kaise kaam karti hai? | traffic lights
Lift (elevator) kaise kaam karti hai? | elevator working
AC kamre ko thanda kaise karta hai? | air conditioner
Washing machine kapde kaise sukhati hai? | washing machine spin
Cement sukh kar patthar kaise banta hai? | cement setting
Ice cream kaise banti hai? | ice cream making
Doodh se dahi kaise banta hai? | milk to curd
Bread mein chhed (holes) kyun hote hain? | bread holes yeast
Maachis kaise jalti hai? | matchstick lighting
Zip (zipper) kaise kaam karti hai? | zipper
Chai patti kaise banti hai? | tea leaves processing
Samundar se namak kaise banta hai? | salt from sea water
Ganne se cheeni kaise banti hai? | sugar from sugarcane
Tyre kaale kyun hote hain? | tyres black carbon
Railway track pe patthar kyun hote hain? | railway track ballast stones
Hawai jahaz ke peeche safed lakeer kyun banti hai? | airplane contrails
Escalator kaise chalta hai? | escalator
Taala aur chaabi kaise kaam karte hain? | lock and key
Dam se bijli kaise banti hai? | hydroelectric dam
RO purifier paani kaise saaf karta hai? | ro water purifier
Fire extinguisher aag kaise bujhata hai? | fire extinguisher
Plastic kaise banta hai? | plastic making
Mobile ka network tower kaise kaam karta hai? | mobile tower
Petrol gaadi kaise chalata hai? | petrol engine
Chhata (umbrella) paani kyun nahi aane deta? | waterproof umbrella fabric
""",
"life_skills": """
Pomodoro technique se padhai kaise karein? | pomodoro technique
Cheezein lambe time tak yaad kaise rakhein? | spaced repetition memory
2-minute rule se aalas kaise bhagayein? | two minute rule
Roz 1% better banne ka jaadu | one percent better habits
Fake news kaise pehchanein? | spotting fake news
Strong password kaise banayein? | strong password
Logon ke saamne confidently kaise bolein? | public speaking
Eisenhower matrix: kaam priority kaise karein? | eisenhower matrix
Achhi neend padhai mein kaise madad karti hai? | sleep and learning
Tez padhna (speed reading) kaise seekhein? | speed reading
Achha listener kaise banein? | active listening
Politely 'na' kaise kahein? | saying no politely
Achha email kaise likhein? | writing good email
SMART goals kya hote hain? | smart goals
Kaam taalna (procrastination) kaise rokein? | procrastination
Notes banane ka Cornell method | cornell note taking
Feynman technique: kuch bhi samajhne ka tareeka | feynman technique
OTP fraud aur online scam se kaise bachein? | online scam otp fraud
Digital detox kya hai? | digital detox
Mushkil decision kaise lein? | decision making
Nayi bhasha jaldi kaise seekhein? | learning new language
Focus kaise badhayein? | improving focus
Gussa kaise control karein? | anger management
Kisi ko feedback kaise dein? | giving feedback
Achha resume kaise banayein? | writing resume
Nutrition label kaise padhein? | reading nutrition label
Time ki value: compound effect of habits | compound effect habits
Galti se seekhne ka tareeka | learning from mistakes
Interview mein kya bolein? | job interview tips
Paisa udhaar maangne aur dene ka sahi tareeka | lending money friends
""",
"india": """
Pure Bharat mein ek hi time zone kyun hai? | india single time zone ist
Tirange ke rang kya kehte hain? | indian flag colors meaning
PIN code ke 6 number kya batate hain? | pin code digits meaning
Bharat mein gaadi left side kyun chalti hai? | driving on left india
Gaadi ki number plate pe MH, DL kya batate hain? | vehicle number plate codes
Mawsynram duniya ki sabse geeli jagah kyun hai? | mawsynram wettest place
Rajasthan mein registaan kyun hai? | thar desert rajasthan
Himalaya abhi bhi kyun badh raha hai? | himalayas still rising
Vivek Express: Bharat ki sabse lambi train | vivek express longest train route
Aam humara rashtriya phal kyun hai? | mango national fruit
Bharat ke note pe kitni bhashayein likhi hoti hain? | languages on currency note
Lonar jheel ulka (meteor) se kaise bani? | lonar lake meteor crater
Meghalaya ke living root bridges | living root bridges meghalaya
Amul ki kahani: doodh se duniya tak | amul cooperative story
Mumbai ke dabbawalas kaise galti nahi karte? | mumbai dabbawalas
Sundarbans ke tiger tairte kyun hain? | sundarbans swimming tigers
Chenab bridge: duniya ka sabse ooncha rail pul | chenab rail bridge
Ladakh thanda registaan kyun hai? | ladakh cold desert
Statue of Unity kitni oonchi hai? | statue of unity height
IST Mirzapur se kyun tay hota hai? | ist 82.5 meridian mirzapur
Dal Lake ka tairta post office | floating post office dal lake
Majuli: duniya ka sabse bada nadi dweep | majuli river island
Ladakh ki Magnetic Hill ka raaz | magnetic hill ladakh illusion
Konkan Railway ki surangon ki kahani | konkan railway tunnels
Bharat ka pehla satellite Aryabhata | aryabhata satellite
Chilika jheel aur Irrawaddy dolphins | chilika lake dolphins
Kolkata ke tram ki kahani | kolkata tram history
Bharat mein 6 ritu (seasons) kaun si hain? | six seasons india ritu
Gir ke sher sirf Gujarat mein kyun? | asiatic lions gir
Indian Railways train number kaise tay hote hain? | indian railways train numbers
""",
}

out = []
for cat, block in BANK.items():
    rows = [r for r in block.strip().splitlines() if r.strip()]
    for i, r in enumerate(rows, 1):
        title, key = [x.strip() for x in r.split("|")]
        out.append({"id": f"{cat[:3]}-{i:03d}", "category": cat, "title": title, "key": key})

here = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(here, "..", "data", "topics.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(f"wrote {len(out)} topics to data/topics.json")

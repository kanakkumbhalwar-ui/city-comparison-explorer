from flask import Flask, render_template, request
import requests
import time

app = Flask(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
AQI_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

CITY_CACHE = {}
CACHE_DURATION = 300

CITY_DATA = {
    "mumbai": {"latitude": 19.0760, "longitude": 72.8777, "population": 12442373},
    "pune": {"latitude": 18.5204, "longitude": 73.8567, "population": 3124458},
    "nagpur": {"latitude": 21.1458, "longitude": 79.0882, "population": 2405665},
    "nashik": {"latitude": 19.9975, "longitude": 73.7898, "population": 1486053},
    "jaipur": {"latitude": 26.9124, "longitude": 75.7873, "population": 3046163},
    "ahmedabad": {"latitude": 23.0225, "longitude": 72.5714, "population": 5570585},
    "hyderabad": {"latitude": 17.3850, "longitude": 78.4867, "population": 6731790},
    "chennai": {"latitude": 13.0827, "longitude": 80.2707, "population": 4646732},
    "kolkata": {"latitude": 22.5726, "longitude": 88.3639, "population": 4496694},
    "delhi": {"latitude": 28.6139, "longitude": 77.2090, "population": 11034555},
    "bengaluru": {"latitude": 12.9716, "longitude": 77.5946, "population": 8443675},
    "bangalore": {"latitude": 12.9716, "longitude": 77.5946, "population": 8443675},
    "surat": {"latitude": 21.1702, "longitude": 72.8311, "population": 4462002},
    "indore": {"latitude": 22.7196, "longitude": 75.8577, "population": 1960631},
    "lucknow": {"latitude": 26.8467, "longitude": 80.9462, "population": 2815601},
    "bhopal": {"latitude": 23.2599, "longitude": 77.4126, "population": 1798218},
    "patna": {"latitude": 25.5941, "longitude": 85.1376, "population": 1684222},
    "kochi": {"latitude": 9.9312, "longitude": 76.2673, "population": 677381},
    "goa": {"latitude": 15.4909, "longitude": 73.8278, "population": 1458545},
}

CITY_INFO = {
 "mumbai": dict(state="Maharashtra", lang="Marathi, Hindi", edu=9, colleges="IIT Bombay, Mumbai University, NMIMS", pg=12000, student=22000, job=10, companies="TCS, Reliance, Banks, Film Industry", salary="Rs 5-10 LPA", rent=28000, metro="Yes", tour=9, places="Gateway of India, Marine Drive, Juhu Beach, Elephanta Caves, Bandra-Worli Sea Link", food="Vada Pav, Pav Bhaji, Bhel Puri", best="Nov-Feb", trip=10000, live=7, cost=45000, safety=8, crowd="Very High"),
 "pune": dict(state="Maharashtra", lang="Marathi, Hindi", edu=10, colleges="SPPU, COEP, Symbiosis, Fergusson College", pg=7000, student=14000, job=9, companies="Infosys, TCS, Wipro, Bajaj, Persistent", salary="Rs 4-9 LPA", rent=16000, metro="Yes", tour=8, places="Shaniwar Wada, Sinhagad Fort, Aga Khan Palace, Dagdusheth Temple, Lonavala nearby", food="Misal Pav, Mastani, Bhakarwadi", best="Oct-Feb", trip=7000, live=9, cost=30000, safety=8, crowd="High"),
 "nagpur": dict(state="Maharashtra", lang="Marathi, Hindi", edu=8, colleges="RTMNU, VNIT, AIIMS Nagpur, Raisoni", pg=5000, student=10000, job=7, companies="TCS, HCL, Mahindra, Haldiram", salary="Rs 3-6 LPA", rent=10000, metro="Yes", tour=7, places="Deekshabhoomi, Futala Lake, Raman Science Centre, Zero Mile, Tadoba nearby", food="Saoji Chicken, Tarri Poha, Orange Barfi", best="Oct-Feb", trip=5000, live=8, cost=22000, safety=8, crowd="Medium"),
 "nashik": dict(state="Maharashtra", lang="Marathi, Hindi", edu=7, colleges="KK Wagh, Sandip University, MVP Colleges", pg=4500, student=9000, job=6, companies="Mahindra, Bosch, HAL, Wineries", salary="Rs 3-5 LPA", rent=9000, metro="No", tour=8, places="Trimbakeshwar, Panchavati, Sula Vineyards, Ramkund, Anjaneri", food="Misal, Sabudana Vada, Grapes", best="Oct-Mar", trip=5000, live=8, cost=20000, safety=8, crowd="Medium"),
 "jaipur": dict(state="Rajasthan", lang="Hindi, Rajasthani", edu=8, colleges="MNIT, Rajasthan University, Manipal Jaipur", pg=5500, student=11000, job=7, companies="Infosys, Genpact, Tourism, Jewellery", salary="Rs 3-6 LPA", rent=11000, metro="Yes", tour=10, places="Hawa Mahal, Amber Fort, City Palace, Jantar Mantar, Nahargarh", food="Dal Baati, Pyaaz Kachori, Ghewar", best="Oct-Mar", trip=7000, live=8, cost=24000, safety=7, crowd="High"),
 "ahmedabad": dict(state="Gujarat", lang="Gujarati, Hindi", edu=9, colleges="IIM Ahmedabad, Gujarat University, Nirma", pg=6000, student=12000, job=8, companies="TCS, Adani, Zydus, Textile Industry", salary="Rs 4-8 LPA", rent=13000, metro="Yes", tour=7, places="Sabarmati Ashram, Kankaria Lake, Adalaj Stepwell, Science City", food="Dhokla, Fafda Jalebi, Gujarati Thali", best="Nov-Feb", trip=6000, live=8, cost=26000, safety=9, crowd="High"),
 "hyderabad": dict(state="Telangana", lang="Telugu, Hindi, Urdu", edu=9, colleges="IIT Hyderabad, Osmania University, IIIT Hyderabad", pg=7000, student=14000, job=10, companies="Microsoft, Google, Amazon, TCS, Infosys", salary="Rs 5-12 LPA", rent=15000, metro="Yes", tour=8, places="Charminar, Golconda Fort, Hussain Sagar, Ramoji Film City, Birla Mandir", food="Hyderabadi Biryani, Haleem, Irani Chai", best="Oct-Feb", trip=7000, live=9, cost=30000, safety=8, crowd="High"),
 "chennai": dict(state="Tamil Nadu", lang="Tamil, English", edu=9, colleges="IIT Madras, Anna University, Loyola College", pg=6500, student=13000, job=9, companies="TCS, Infosys, Hyundai, Ford, Cognizant", salary="Rs 4-9 LPA", rent=14000, metro="Yes", tour=7, places="Marina Beach, Kapaleeshwarar Temple, Fort St George, Mahabalipuram nearby", food="Idli Dosa, Filter Coffee, Chettinad Chicken", best="Nov-Feb", trip=7000, live=7, cost=28000, safety=8, crowd="High"),
 "kolkata": dict(state="West Bengal", lang="Bengali, Hindi", edu=9, colleges="Jadavpur University, Presidency, IIM Calcutta", pg=5000, student=10000, job=7, companies="TCS, Wipro, ITC, Coal India", salary="Rs 3-7 LPA", rent=11000, metro="Yes", tour=8, places="Victoria Memorial, Howrah Bridge, Dakshineswar, Park Street, Kumartuli", food="Rosogolla, Mishti Doi, Kathi Roll, Fish Curry", best="Oct-Feb", trip=6000, live=8, cost=23000, safety=7, crowd="High"),
 "delhi": dict(state="Delhi", lang="Hindi, English", edu=10, colleges="DU, IIT Delhi, JNU, AIIMS", pg=9000, student=18000, job=10, companies="Google, Microsoft, Startups, Govt Offices", salary="Rs 5-12 LPA", rent=20000, metro="Yes", tour=10, places="India Gate, Red Fort, Qutub Minar, Lotus Temple, Humayun Tomb", food="Chole Bhature, Paratha, Butter Chicken, Chaat", best="Oct-Mar", trip=9000, live=6, cost=38000, safety=6, crowd="Very High"),
 "bengaluru": dict(state="Karnataka", lang="Kannada, English, Hindi", edu=9, colleges="IISc, Christ University, RV College, PES", pg=8000, student=16000, job=10, companies="Google, Microsoft, Amazon, Flipkart, Infosys", salary="Rs 6-14 LPA", rent=18000, metro="Yes", tour=7, places="Lalbagh, Cubbon Park, Bangalore Palace, ISKCON, Nandi Hills nearby", food="Masala Dosa, Bisi Bele Bath, Filter Coffee", best="All Year", trip=8000, live=8, cost=35000, safety=7, crowd="Very High"),
 "surat": dict(state="Gujarat", lang="Gujarati, Hindi", edu=7, colleges="SVNIT, Veer Narmad University", pg=5000, student=10000, job=8, companies="Diamond Industry, Textile, Reliance, ONGC", salary="Rs 3-7 LPA", rent=10000, metro="Under Construction", tour=6, places="Dumas Beach, Surat Castle, Science Centre, Ambika Niketan", food="Surti Locho, Undhiyu, Ghari", best="Nov-Feb", trip=5000, live=8, cost=22000, safety=9, crowd="High"),
 "indore": dict(state="Madhya Pradesh", lang="Hindi", edu=8, colleges="IIM Indore, IIT Indore, DAVV", pg=5000, student=10000, job=7, companies="TCS, Infosys, Impetus, Yash Technologies", salary="Rs 3-7 LPA", rent=10000, metro="Under Construction", tour=7, places="Rajwada, Sarafa Bazaar, Lal Bagh Palace, Patalpani Waterfall", food="Poha Jalebi, Bhutte Ka Kees, Sarafa Street Food", best="Oct-Mar", trip=5000, live=9, cost=21000, safety=8, crowd="Medium"),
 "lucknow": dict(state="Uttar Pradesh", lang="Hindi, Urdu", edu=8, colleges="Lucknow University, IIM Lucknow, KGMU", pg=5000, student=10000, job=6, companies="TCS, HCL, Govt Offices", salary="Rs 3-6 LPA", rent=10000, metro="Yes", tour=8, places="Bara Imambara, Rumi Darwaza, Residency, Hazratganj", food="Tunday Kebab, Biryani, Basket Chaat", best="Oct-Mar", trip=5500, live=8, cost=21000, safety=7, crowd="High"),
 "bhopal": dict(state="Madhya Pradesh", lang="Hindi", edu=7, colleges="MANIT, Barkatullah University, AIIMS Bhopal", pg=4500, student=9000, job=6, companies="TCS, BHEL, Govt Offices", salary="Rs 3-5 LPA", rent=9000, metro="Under Construction", tour=7, places="Upper Lake, Van Vihar, Taj-ul-Masajid, Sanchi nearby", food="Poha, Bhopali Gosht, Jalebi", best="Oct-Mar", trip=5000, live=8, cost=20000, safety=8, crowd="Medium"),
 "patna": dict(state="Bihar", lang="Hindi, Magahi", edu=7, colleges="Patna University, IIT Patna, AIIMS Patna", pg=4000, student=8500, job=5, companies="TCS, Govt Offices, Banks", salary="Rs 2.5-5 LPA", rent=8000, metro="Under Construction", tour=6, places="Golghar, Patna Sahib Gurudwara, Bihar Museum, Gandhi Maidan", food="Litti Chokha, Sattu Paratha, Khaja", best="Oct-Mar", trip=4500, live=6, cost=18000, safety=6, crowd="High"),
 "kochi": dict(state="Kerala", lang="Malayalam, English", edu=8, colleges="CUSAT, Sacred Heart College, Rajagiri", pg=5500, student=11000, job=7, companies="TCS, Wipro, Infopark, Port and Shipping", salary="Rs 3-7 LPA", rent=11000, metro="Yes", tour=9, places="Fort Kochi, Chinese Fishing Nets, Mattancherry Palace, Marine Drive, Alleppey nearby", food="Kerala Sadya, Appam, Fish Curry", best="Oct-Mar", trip=8000, live=9, cost=24000, safety=9, crowd="Medium"),
 "goa": dict(state="Goa", lang="Konkani, Hindi, English", edu=6, colleges="Goa University, BITS Pilani Goa, NIT Goa", pg=7000, student=15000, job=6, companies="Tourism, Hotels, IT Startups, Pharma", salary="Rs 3-6 LPA", rent=15000, metro="No", tour=10, places="Baga Beach, Basilica of Bom Jesus, Dudhsagar Falls, Fort Aguada, Palolem Beach", food="Fish Thali, Prawn Curry, Bebinca", best="Nov-Feb", trip=12000, live=8, cost=32000, safety=8, crowd="High in Season"),
}
CITY_INFO["bangalore"] = CITY_INFO["bengaluru"]

MH_CITIES = [
 ("thane",19.2183,72.9781,1841488,8,9000,9,22000,7,8000,7,40000,8,"Very High","Mumbai University Colleges, D Y Patil, VPM College","TCS, Bayer, IT Parks, Banks","Upvan Lake, Yeoor Hills, Talao Pali, Viviana Mall","Vada Pav, Misal, Seafood"),
 ("sambhajinagar",19.8762,75.3433,1175116,8,5000,7,10000,9,6500,8,22000,7,"High","Dr BAMU, MGM University, Govt Medical College","Bajaj Auto, Siemens, Skoda, Wockhardt","Ajanta Caves, Ellora Caves, Bibi Ka Maqbara, Daulatabad Fort","Naan Qalia, Tahri, Imarti"),
 ("solapur",17.6599,75.9064,951118,7,4000,6,8000,6,4500,7,18000,7,"Medium","Solapur University, Walchand Institute, Govt Medical College","Textile Mills, Sugar Factories, NTPC","Siddheshwar Temple, Bhuikot Fort, Pandharpur nearby","Shenga Chutney, Solapuri Chadar, Jowar Bhakri"),
 ("kolhapur",16.7050,74.2433,549236,8,4500,6,9000,8,5500,8,20000,8,"Medium","Shivaji University, KIT College, D Y Patil","Foundry Industry, Sugar Factories, Textile","Mahalaxmi Temple, Rankala Lake, Panhala Fort, Jyotiba","Kolhapuri Misal, Tambada Rassa, Pandhara Rassa"),
 ("amravati",20.9374,77.7796,646801,7,4000,6,8000,6,4500,8,18000,8,"Medium","Sant Gadge Baba Amravati University, Govt Medical College, HVPM","MIDC Industries, Cotton Trade, Banks","Ambadevi Temple, Chikhaldara nearby, Melghat Tiger Reserve","Saoji Food, Tarri Poha, Santra Barfi"),
 ("nanded",19.1383,77.3210,550439,7,4000,5,8000,7,4500,7,18000,7,"Medium","SRTM University, Govt Medical College, SGGS Institute","MIDC, Sugar Factories, Banks","Hazur Sahib Gurudwara, Nanded Fort, Godavari Ghat","Biryani, Naan, Local Sweets"),
 ("sangli",16.8524,74.5815,502697,7,4000,6,8000,6,4500,8,18000,8,"Medium","Walchand College of Engineering, Govt Medical College","Sugar Factories, Turmeric Trade, MIDC","Ganpati Temple, Krishna River Ghat, Sangli Fort","Misal, Bhadang, Turmeric Milk"),
 ("malegaon",20.5579,74.5089,471006,6,3500,5,7000,5,4000,6,16000,6,"High","MSG College, KBH Dental College","Powerloom Textile Industry","Malegaon Fort, Mausam River","Biryani, Malpua, Kebabs"),
 ("jalgaon",21.0077,75.5626,460468,7,4000,6,8000,6,4500,7,18000,7,"Medium","North Maharashtra University, Govt Medical College, SSBT College","Jain Irrigation, Banana Trade, MIDC","Ajanta nearby, Mehrun Lake, Gandhi Research Foundation","Bharit Bhakri, Banana Chips, Shev Bhaji"),
 ("akola",20.7002,77.0082,425817,7,3800,5,7500,5,4200,7,17000,7,"Medium","Dr PDKV Agriculture University, Govt Medical College","Cotton Trade, Oil Mills, MIDC","Raj Rajeshwar Temple, Akola Fort, Narnala Fort nearby","Saoji Food, Poha, Local Sweets"),
 ("latur",18.4088,76.5604,382754,7,3800,5,7500,5,4200,7,17000,7,"Medium","Dayanand College, Govt Medical College, MIT Latur","MIDC, Sugar Factories, Banks","Ausa Fort, Udgir Fort nearby, Ganj Golai","Bhakri, Thecha, Local Sweets"),
 ("dhule",20.9042,74.7749,375578,6,3500,5,7000,5,4000,7,16000,7,"Medium","SSVPS College, Govt Medical College","MIDC, Cotton and Groundnut Trade","Laling Fort, Ekvira Temple, Songir Fort","Bharit, Shev Bhaji, Khichdi"),
 ("ahmednagar",19.0948,74.7480,350905,7,4000,6,8000,7,5000,8,18000,8,"Medium","Ahmednagar College, Govt Medical College, Pravara Institute","MIDC, Sugar Factories, Vehicle Research","Ahmednagar Fort, Chand Bibi Mahal, Shirdi nearby, Bhandardara nearby","Misal, Bhakri, Local Sweets"),
 ("chandrapur",19.9615,79.2961,321036,6,3800,6,8000,7,5000,7,18000,7,"Medium","Gondwana University, Govt Medical College, Rajiv Gandhi College","Coal Mines, Thermal Power Plant, Cement Factories","Tadoba Tiger Reserve, Mahakali Temple, Chandrapur Fort","Saoji Food, Tarri Poha"),
 ("parbhani",19.2686,76.7641,307191,6,3500,5,7000,5,4000,7,16000,7,"Medium","VNMKV Agriculture University, Govt Medical College","MIDC, Cotton Trade","Turab-ul-Haq Dargah, Jintur Caves nearby","Biryani, Local Sweets"),
 ("jalna",19.8347,75.8816,285577,6,3500,6,7500,5,4200,7,17000,7,"Medium","MSS College, Govt Medical College","Steel Industry, Seed Companies, MIDC","Moti Talav, Jalna Fort, Rajur Ganpati nearby","Biryani, Local Sweets"),
 ("satara",17.6805,74.0183,120195,7,4000,5,8000,8,6000,9,19000,9,"Low","Yashwantrao Chavan Institute, Govt Medical College","MIDC, Sugar Factories","Kaas Plateau, Sajjangad, Thoseghar Waterfall, Ajinkyatara Fort","Misal, Kandi Pedha, Bhakri"),
 ("beed",18.9891,75.7601,146709,6,3300,4,6500,5,4000,7,15000,7,"Low","Balbhim College, Govt Medical College","Sugar Factories, Banks","Kankaleshwar Temple, Khazana Well, Parli Vaijnath nearby","Bhakri, Thecha, Local Sweets"),
 ("yavatmal",20.3899,78.1307,116714,6,3500,5,7000,5,4200,7,16000,7,"Low","Amolakchand College, Govt Medical College","Cotton Trade, MIDC","Tipeshwar Wildlife Sanctuary, Chintamani Temple","Saoji Food, Poha"),
 ("gondia",21.4624,80.2210,132813,6,3500,5,7000,6,4500,7,16000,7,"Low","DB Science College, Govt Medical College","Rice Mills, MIDC, Railways","Navegaon National Park, Nagzira Sanctuary nearby, Hazra Falls","Rice Dishes, Saoji Food"),
 ("wardha",20.7453,78.6022,106444,7,3800,5,7500,7,4500,8,17000,8,"Low","MGIMS Sevagram, Datta Meghe Institute, Bajaj Science College","MIDC, Cotton Trade, Banks","Sevagram Ashram, Pavnar Ashram, Gitai Mandir","Tarri Poha, Saoji Food, Orange"),
 ("bhandara",21.1667,79.6500,91963,6,3400,5,7000,6,4300,7,16000,8,"Low","JM Patel College, Govt Medical College","Ordnance Factory, Rice Mills, MIDC","Ambagarh Fort, Gosikhurd Dam, Lakes of Bhandara","Rice Dishes, Saoji Food"),
 ("hinganghat",20.5167,78.8333,101805,5,3200,4,6500,4,3800,7,15000,7,"Low","Smt S R Mohota College","Cotton Mills, MIDC","Wardha River, Local Temples","Tarri Poha, Saoji Food"),
 ("baramati",18.1517,74.5772,54370,7,4200,6,8500,6,5000,8,19000,8,"Low","Vidya Pratishthan, Govt Medical College, TC College","MIDC, Piaggio, Sugar Factories, Dairy","Bhigwan Bird Sanctuary nearby, Janvastu Museum","Misal, Bhakri, Local Sweets"),
 ("ratnagiri",16.9902,73.3120,76001,6,4200,5,9000,9,7000,8,20000,9,"Low","Govt Medical College, Gogate Joglekar College","Fishing, Alphonso Mango Trade, MIDC","Ganpatipule, Ratnadurg Fort, Bhatye Beach, Thiba Palace","Malvani Fish Thali, Alphonso Mango, Solkadhi"),
 ("alibag",18.6414,72.8722,20743,5,5000,5,11000,9,8000,8,24000,8,"Medium","JS College Alibag","Tourism, Fishing, Hotels","Alibag Beach, Kolaba Fort, Kashid Beach, Murud Janjira nearby","Seafood Thali, Solkadhi"),
 ("palghar",19.6967,72.7699,68798,6,6000,7,13000,7,6500,7,26000,7,"Medium","SDSM College, St John College","MIDC Tarapur, Chemical Industry, Fishing","Kelva Beach, Shirgaon Fort, Dahanu nearby","Seafood, Warli Food"),
 ("nandurbar",21.3747,74.2400,111037,5,3200,4,6500,5,4000,6,15000,7,"Low","SSVPS College, Govt Medical College","MIDC, Agriculture Trade","Toranmal Hill Station nearby, Prakasha Temple","Bharit, Bhakri, Local Food"),
 ("dharashiv",18.1860,76.0419,112085,6,3400,5,7000,6,4500,7,16000,7,"Low","Terna College, Govt Medical College","MIDC, Sugar Factories","Tuljapur Temple nearby, Dharashiv Caves, Naldurg Fort nearby","Bhakri, Thecha, Local Sweets"),
 ("hingoli",19.7173,77.1454,85103,5,3200,4,6500,6,4500,7,15000,7,"Low","Adarsh College, Govt Medical College","MIDC, Agriculture","Aundha Nagnath Temple, Mallinath Digambar Jain Temple","Bhakri, Local Sweets"),
 ("washim",20.1110,77.1330,78947,5,3200,4,6500,5,4000,7,15000,7,"Low","RAS College, Govt Medical College","Cotton Trade, MIDC","Balaji Temple, Pocha Devi Temple","Saoji Food, Poha"),
 ("gadchiroli",20.1809,80.0030,54152,5,3200,4,6500,6,4500,6,15000,6,"Low","Govt Medical College, Mahatma Gandhi College","Paper Mill, Forest Department, Mining","Markanda Temple, Chaprala Wildlife Sanctuary, Forest Area","Rice Dishes, Local Food"),
]

for (name, lat, lon, pop, edu, pg, job, rent, tour, trip, live, cost, safety, crowd,
     colleges, companies, places, food) in MH_CITIES:
    CITY_DATA[name] = {"latitude": lat, "longitude": lon, "population": pop}
    CITY_INFO[name] = dict(state="Maharashtra", lang="Marathi, Hindi", edu=edu, colleges=colleges, pg=pg,
        student=pg + 6000, job=job, companies=companies,
        salary="Rs 4-8 LPA" if job >= 8 else "Rs 3-6 LPA" if job >= 6 else "Rs 2.5-5 LPA",
        rent=rent, metro="Under Construction" if name == "thane" else "No",
        tour=tour, places=places, food=food, best="Oct-Feb", trip=trip, live=live,
        cost=cost, safety=safety, crowd=crowd)

OTHER_CITIES = [
 ("kota","Rajasthan","Hindi",25.2138,75.8648,1001365,10,6000,5,9000,6,5000,7,19000,8,"Medium","Allen, Resonance, Vibrant, IIT Coaching Hub","Coaching Institutes, Chambal Fertilizers, Kota Thermal","Chambal Riverfront, Kota Barrage, Seven Wonders Park, Garadia Mahadev","Kota Kachori, Dal Baati, Kota Doria Saree"),
 ("chandigarh","Chandigarh","Hindi, Punjabi",30.7333,76.7794,1054686,9,8000,8,16000,8,7500,9,32000,9,"Medium","Panjab University, PEC, Govt Medical College","Infosys, Tech Mahindra, IT Park, Banks","Rock Garden, Sukhna Lake, Rose Garden, Sector 17","Butter Chicken, Chole Bhature, Lassi"),
 ("dehradun","Uttarakhand","Hindi",30.3165,78.0322,578420,8,6000,6,11000,8,7000,9,24000,8,"Medium","Doon University, UPES, Graphic Era, IMA","ONGC, Survey of India, IT Companies","Robber's Cave, Sahastradhara, Mindrolling Monastery, Mussoorie nearby","Garhwali Food, Momos, Bakery Items"),
 ("varanasi","Uttar Pradesh","Hindi",25.3176,82.9739,1198491,8,4500,6,8500,10,6000,7,19000,7,"High","BHU, IIT BHU, Mahatma Gandhi Kashi Vidyapith","DLW, Silk Industry, Tourism, Banks","Kashi Vishwanath Temple, Dashashwamedh Ghat, Sarnath, Ganga Aarti","Banarasi Paan, Kachori Sabzi, Malaiyo, Lassi"),
 ("agra","Uttar Pradesh","Hindi",27.1767,78.0081,1585704,7,4500,6,8500,10,6500,7,19000,7,"High","Dr B R Ambedkar University, Dayalbagh Institute","Shoe Industry, Tourism, Handicraft","Taj Mahal, Agra Fort, Fatehpur Sikri, Mehtab Bagh","Agra Petha, Bedai Jalebi, Mughlai Food"),
 ("kanpur","Uttar Pradesh","Hindi",26.4499,80.3319,2767031,8,4500,6,8500,6,5000,7,19000,7,"High","IIT Kanpur, CSJM University, GSVM Medical College","Leather Industry, Textile Mills, HAL, Ordnance Factory","Kanpur Zoo, Moti Jheel, JK Temple, Bithoor","Thaggu Ke Laddu, Biryani, Chaat"),
 ("prayagraj","Uttar Pradesh","Hindi",25.4358,81.8463,1117094,8,4500,6,8500,8,5500,7,19000,7,"High","Allahabad University, MNNIT, Govt Medical College","BPCL, IFFCO, Govt Offices, Banks","Triveni Sangam, Allahabad Fort, Anand Bhavan, Kumbh Mela","Kachori, Lassi, Chaat"),
 ("ranchi","Jharkhand","Hindi",23.3441,85.3096,1073440,7,4500,6,8500,6,5000,7,19000,7,"Medium","Ranchi University, BIT Mesra, RIMS","HEC, SAIL, Coal India, Banks","Dassam Falls, Hundru Falls, Rock Garden, Jagannath Temple","Litti Chokha, Dhuska, Rugra"),
 ("raipur","Chhattisgarh","Hindi, Chhattisgarhi",21.2514,81.6296,1010087,7,4500,6,8500,6,5000,8,19000,7,"Medium","Pt Ravishankar Shukla University, AIIMS Raipur, NIT Raipur","Steel Plants, BALCO, Cement Industry","Mahant Ghasidas Museum, Nandan Van Zoo, Rajiv Lochan Temple","Chila, Faraa, Bafauri"),
 ("bhubaneswar","Odisha","Odia, Hindi",20.2961,85.8245,837737,8,5000,7,10000,8,6000,8,22000,8,"Medium","KIIT, IIT Bhubaneswar, Utkal University, AIIMS","Infosys, TCS, Tech Mahindra, Nalco","Lingaraj Temple, Udayagiri Caves, Nandankanan Zoo, Puri nearby","Odia Thali, Dalma, Chhena Poda"),
 ("guwahati","Assam","Assamese, Hindi",26.1445,91.7362,957352,7,5000,6,10000,7,6500,7,22000,7,"High","Gauhati University, IIT Guwahati, Govt Medical College","Oil India, Banks, Tea Trade, Railways","Kamakhya Temple, Umananda Island, Brahmaputra River Cruise","Assamese Thali, Masor Tenga, Pitha"),
 ("coimbatore","Tamil Nadu","Tamil, English",11.0168,76.9558,1050721,8,5500,8,11000,7,6000,8,24000,8,"High","Anna University Regional, PSG Tech, Bharathiar University","Textile Mills, Pump Industry, TCS, Bosch","Marudhamalai Temple, VOC Park, Isha Yoga Centre, Ooty nearby","Idli Dosa, Kongu Biryani, Filter Coffee"),
 ("mysuru","Karnataka","Kannada, English",12.2958,76.6394,887446,8,5500,7,11000,9,6500,9,23000,9,"Medium","University of Mysore, SJCE, Govt Medical College","Infosys, Wipro, Silk Industry, Tourism","Mysore Palace, Chamundi Hills, Brindavan Gardens, Mysore Zoo","Mysore Pak, Masala Dosa, Filter Coffee"),
 ("mangaluru","Karnataka","Kannada, Tulu",12.9141,74.8560,484785,7,5000,7,10000,8,6500,8,22000,8,"Medium","Mangalore University, NITK Surathkal, Kasturba Medical College","MRPL, BASF, Port, Banks, IT Companies","Panambur Beach, Kadri Temple, St Aloysius Chapel, Ullal Beach","Mangalorean Fish Curry, Neer Dosa, Kori Rotti"),
 ("thiruvananthapuram","Kerala","Malayalam, English",8.5241,76.9366,743691,8,5500,7,11000,8,7000,8,23000,9,"Medium","University of Kerala, Govt Medical College, IIST","Technopark IT, ISRO, Infosys, UST","Padmanabhaswamy Temple, Kovalam Beach, Napier Museum, Poovar","Kerala Sadya, Appam, Fish Curry"),
 ("visakhapatnam","Andhra Pradesh","Telugu, English",17.6868,83.2185,1730320,8,5500,8,11000,8,6500,8,24000,8,"High","Andhra University, GITAM, Govt Medical College","Steel Plant, Port, HPCL, IT Companies, Navy","RK Beach, Kailasagiri, Submarine Museum, Araku Valley nearby","Andhra Biryani, Seafood, Pootharekulu"),
 ("vijayawada","Andhra Pradesh","Telugu",16.5062,80.6480,1048240,7,5000,7,10000,6,5500,7,22000,7,"High","Acharya Nagarjuna University, Govt Medical College, KL University","Power Plants, Banks, Trade, Railways","Kanaka Durga Temple, Prakasam Barrage, Undavalli Caves","Andhra Thali, Biryani, Punugulu"),
 ("vadodara","Gujarat","Gujarati, Hindi",22.3072,73.1812,1666703,8,5500,8,11000,7,6000,8,24000,9,"High","MS University Baroda, Govt Medical College, Parul University","ONGC, IOCL, L&T, Alembic Pharma","Laxmi Vilas Palace, Sayaji Garden, Champaner nearby, Statue of Unity nearby","Sev Usal, Gujarati Thali, Fafda"),
 ("rajkot","Gujarat","Gujarati, Hindi",22.3039,70.8022,1286678,7,5000,7,10000,6,5500,8,22000,9,"High","Saurashtra University, Govt Medical College, RK University","Engineering Industry, Auto Parts, Jewellery, Oil Mills","Watson Museum, Race Course, Rotary Dolls Museum","Gathiya, Gujarati Thali, Ice Gola"),
 ("udaipur","Rajasthan","Hindi, Mewari",24.5854,73.7125,451735,7,5000,6,10000,10,7500,8,22000,8,"Medium","Mohanlal Sukhadia University, Govt Medical College, IIM Udaipur","Tourism, Hotels, Marble Industry, Hindustan Zinc","Lake Pichola, City Palace, Fateh Sagar Lake, Sajjangarh","Dal Baati, Laal Maas, Kachori"),
 ("jodhpur","Rajasthan","Hindi, Marwari",26.2389,73.0243,1033756,7,4500,6,9000,9,6500,7,20000,7,"High","JNVU, IIT Jodhpur, AIIMS Jodhpur, MBM University","Handicraft, Tourism, Air Force, Banks","Mehrangarh Fort, Umaid Bhawan Palace, Jaswant Thada, Clock Tower","Mirchi Bada, Mawa Kachori, Laal Maas"),
 ("ludhiana","Punjab","Punjabi, Hindi",30.9010,75.8573,1618879,7,5500,8,11000,6,5500,7,24000,7,"High","Punjab Agricultural University, Govt Medical College, PCTE","Hosiery Industry, Cycle Industry, Hero Cycles, Textile","Punjab Agricultural Museum, Rakh Bagh, Gurudwara Nanaksar","Butter Chicken, Amritsari Kulcha, Lassi"),
 ("amritsar","Punjab","Punjabi, Hindi",31.6340,74.8723,1132761,7,5000,6,10000,10,6500,7,22000,7,"High","Guru Nanak Dev University, Govt Medical College","Tourism, Textile, Banks, Border Trade","Golden Temple, Jallianwala Bagh, Wagah Border, Gobindgarh Fort","Amritsari Kulcha, Lassi, Langar Food"),
 ("srinagar","Jammu and Kashmir","Kashmiri, Urdu, Hindi",34.0837,74.7973,1180570,7,5500,5,11000,10,9000,7,24000,6,"Medium","University of Kashmir, Govt Medical College, NIT Srinagar","Tourism, Handicraft, Banks, Govt Offices","Dal Lake, Mughal Gardens, Shankaracharya Temple, Gulmarg nearby","Wazwan, Kahwa, Rogan Josh"),
 ("haridwar","Uttarakhand","Hindi",29.9457,78.1642,228832,6,4500,6,9000,9,6000,7,20000,7,"High","Gurukul Kangri University, Dev Sanskriti University","BHEL, Patanjali, SIDCUL Industries, Tourism","Har Ki Pauri, Ganga Aarti, Mansa Devi Temple, Chandi Devi","Aloo Puri, Lassi, Sweets"),
 ("gwalior","Madhya Pradesh","Hindi",26.2183,78.1828,1054420,7,4500,6,8500,7,5500,7,19000,7,"High","Jiwaji University, IITM Gwalior, Govt Medical College","Cadbury, Surya Roshni, Air Force, Banks","Gwalior Fort, Jai Vilas Palace, Sas Bahu Temple, Tansen Tomb","Bedai, Jalebi, Gajak"),
 ("jabalpur","Madhya Pradesh","Hindi",23.1815,79.9864,1081677,7,4500,6,8500,7,5500,7,19000,7,"Medium","Rani Durgavati University, Govt Medical College, IIITDM","Ordnance Factory, Vehicle Factory, Railways","Bhedaghat Marble Rocks, Dhuandhar Falls, Madan Mahal Fort","Poha, Jalebi, Local Sweets"),
 ("jamshedpur","Jharkhand","Hindi",22.8046,86.2029,629659,7,5000,8,10000,6,5500,8,22000,8,"Medium","NIT Jamshedpur, XLRI, Govt Medical College","Tata Steel, Tata Motors, Tinplate, Banks","Jubilee Park, Dalma Wildlife Sanctuary, Dimna Lake","Litti Chokha, Local Sweets"),
 ("puducherry","Puducherry","Tamil, English, French",11.9416,79.8083,244377,7,5500,6,11000,9,7500,8,23000,8,"Medium","Pondicherry University, JIPMER, Govt Medical College","Tourism, IT Companies, Pharma, Fishing","Promenade Beach, Auroville, French Quarter, Paradise Beach","French Food, Seafood, Filter Coffee"),
 ("tirupati","Andhra Pradesh","Telugu",13.6288,79.4192,287035,7,4500,6,9000,10,6000,8,20000,8,"High","Sri Venkateswara University, IIT Tirupati, Govt Medical College","TTD, Tourism, Pharma, Banks","Tirumala Temple, Kapila Theertham, Talakona Waterfall","Laddu Prasadam, Andhra Thali, Dosa"),
 ("warangal","Telangana","Telugu",17.9689,79.5941,704570,7,4500,6,9000,7,5500,7,20000,7,"Medium","Kakatiya University, NIT Warangal, Govt Medical College","Textile, Granite Industry, Banks","Warangal Fort, Thousand Pillar Temple, Bhadrakali Temple","Biryani, Sarva Pindi, Local Sweets"),
 ("belagavi","Karnataka","Kannada, Marathi",15.8497,74.4977,488292,7,4500,6,9000,6,5500,8,19000,8,"Medium","VTU Belagavi, KLE University, Govt Medical College","Foundry Industry, Sugar Factories, Air Force","Belgaum Fort, Gokak Falls nearby, Kamal Basadi","Kunda Sweet, Misal, Jowar Roti"),
 ("hubballi","Karnataka","Kannada",15.3647,75.1240,943788,7,4500,6,9000,6,5500,7,19000,8,"Medium","Karnataka University Dharwad, KIMS, BVB College","Railways, Cotton Trade, MIDC, Banks","Unkal Lake, Nrupatunga Betta, Indira Glass House","Jolada Rotti, Girmit, Dharwad Pedha"),
 ("madurai","Tamil Nadu","Tamil",9.9252,78.1198,1017865,7,4500,6,9000,9,6000,7,20000,7,"High","Madurai Kamaraj University, Govt Medical College, Thiagarajar College","Textile, Tourism, Banks, Honeywell","Meenakshi Temple, Thirumalai Nayakkar Palace, Gandhi Museum","Jigarthanda, Idli, Kari Dosa"),
 ("shimla","Himachal Pradesh","Hindi",31.1048,77.1734,169578,7,6500,5,13000,10,9000,8,28000,9,"Medium","Himachal Pradesh University, Govt Medical College, IIAS","Tourism, Hotels, Govt Offices, Banks","Mall Road, Jakhoo Temple, Kufri, Christ Church","Siddu, Madra, Momos"),
 ("manali","Himachal Pradesh","Hindi",32.2396,77.1887,8096,4,6000,5,12000,10,10000,7,26000,8,"High in Season","Local Colleges, Govt Senior Secondary School","Tourism, Hotels, Adventure Sports","Solang Valley, Rohtang Pass, Hadimba Temple, Old Manali","Siddu, Trout Fish, Momos"),
 ("noida","Uttar Pradesh","Hindi, English",28.5355,77.3910,637272,8,8000,10,17000,6,7000,7,34000,7,"High","Amity University, JIIT, Sharda University nearby","HCL, Adobe, Samsung, Paytm, IT Companies","Sector 18, Worlds of Wonder, Okhla Bird Sanctuary, DLF Mall","Chaat, Momos, North Indian Food"),
 ("gurgaon","Haryana","Hindi, English",28.4595,77.0266,876969,8,9000,10,20000,6,7500,7,38000,7,"High","GD Goenka University, Amity Gurgaon, MDI Gurgaon","Google, Microsoft, Amazon, Flipkart, Cyber City Companies","Cyber Hub, Kingdom of Dreams, Sultanpur Bird Sanctuary, Aravalli Biodiversity Park","North Indian Food, Continental, Street Food"),
]

for (name, state, lang, lat, lon, pop, edu, pg, job, rent, tour, trip, live, cost,
     safety, crowd, colleges, companies, places, food) in OTHER_CITIES:
    CITY_DATA[name] = {"latitude": lat, "longitude": lon, "population": pop}
    CITY_INFO[name] = dict(state=state, lang=lang, edu=edu, colleges=colleges, pg=pg, student=pg + 6000,
        job=job, companies=companies,
        salary="Rs 5-12 LPA" if job >= 10 else "Rs 4-9 LPA" if job >= 8 else "Rs 3-6 LPA" if job >= 6 else "Rs 2.5-5 LPA",
        rent=rent, metro="Yes" if name in ("chandigarh", "noida", "gurgaon") else "No",
        tour=tour, places=places, food=food, best="Oct-Mar", trip=trip, live=live,
        cost=cost, safety=safety, crowd=crowd)

for alias, original in [("aurangabad", "sambhajinagar"), ("osmanabad", "dharashiv"),
                        ("ahilyanagar", "ahmednagar"), ("raigad", "alibag"),
                        ("pondicherry", "puducherry"), ("mysore", "mysuru"),
                        ("mangalore", "mangaluru"), ("trivandrum", "thiruvananthapuram"),
                        ("vizag", "visakhapatnam"), ("allahabad", "prayagraj"),
                        ("banaras", "varanasi"), ("belgaum", "belagavi"),
                        ("gurugram", "gurgaon")]:
    CITY_DATA[alias] = CITY_DATA[original]
    CITY_INFO[alias] = CITY_INFO[original]

WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Rime fog", 51: "Light drizzle", 53: "Drizzle",
    55: "Dense drizzle", 61: "Light rain", 63: "Moderate rain", 65: "Heavy rain",
    71: "Light snow", 73: "Moderate snow", 75: "Heavy snow", 80: "Rain showers",
    81: "Moderate rain showers", 82: "Heavy rain showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Thunderstorm with heavy hail"
}

def get_json(url, params):
    headers = {"User-Agent": "City-Comparison-Explorer/1.0"}
    response = requests.get(url, params=params, timeout=30, headers=headers)
    response.raise_for_status()
    result = response.json()
    if isinstance(result, dict) and result.get("error"):
        raise ValueError(result.get("reason", "API error"))
    return result

def find_place(city):
    key = city.casefold()
    if key in CITY_DATA:
        item = CITY_DATA[key]
        name = "Bengaluru" if key == "bangalore" else city.title()
        return {"name": name, "country": "India", "country_code": "IN", "admin1": "",
                "latitude": item["latitude"], "longitude": item["longitude"],
                "timezone": "Asia/Kolkata", "population": item["population"]}
    result = get_json(GEOCODING_URL, {"name": city, "count": 10, "language": "en", "format": "json"})
    places = result.get("results") or []
    if not places:
        return None
    place = next((p for p in places if p.get("name", "").casefold() == key), places[0])
    return {"name": place["name"], "country": place.get("country", "Unknown"),
            "country_code": place.get("country_code", ""), "admin1": place.get("admin1", ""),
            "latitude": place["latitude"], "longitude": place["longitude"],
            "timezone": place.get("timezone", "Unavailable"), "population": place.get("population")}

def get_wiki_about(name):
    try:
        result = get_json(f"https://en.wikipedia.org/api/rest_v1/page/summary/{name.replace(' ', '_')}", {})
        text = (result.get("extract") or "").strip()
        if text:
            return text[:260].rsplit(" ", 1)[0] + "..."
    except Exception:
        pass
    return f"Famous local places, markets and landmarks of {name}."

def make_fallback_info(place):
    name = place["name"]
    pop = place.get("population") or 300000
    if pop >= 5000000:
        tier = dict(edu=9, pg=10000, student=19000, job=9, salary="Rs 5-11 LPA", rent=20000, metro="Yes", tour=8, trip=9000, live=7, cost=38000, safety=7, crowd="Very High")
    elif pop >= 1000000:
        tier = dict(edu=8, pg=6000, student=12000, job=7, salary="Rs 3-7 LPA", rent=12000, metro="Yes / Planned", tour=7, trip=6500, live=8, cost=25000, safety=7, crowd="High")
    elif pop >= 300000:
        tier = dict(edu=7, pg=4500, student=9500, job=6, salary="Rs 2.5-5 LPA", rent=8500, metro="No", tour=6, trip=5000, live=8, cost=19000, safety=8, crowd="Medium")
    else:
        tier = dict(edu=5, pg=3500, student=7500, job=4, salary="Rs 2-4 LPA", rent=6000, metro="No", tour=5, trip=4000, live=7, cost=15000, safety=8, crowd="Low")
    info = dict(tier)
    info.update({"state": place.get("admin1") or place.get("country", ""),
                 "lang": "Local language, Hindi / English",
                 "colleges": f"Colleges and universities in {name} (estimated from city size)",
                 "companies": f"Local industries, banks, schools, hospitals and govt offices in {name}",
                 "places": get_wiki_about(name),
                 "food": f"Local famous food and street food of {name}", "best": "Oct-Mar"})
    return info

def get_weather(latitude, longitude, city_name=""):
    try:
        weather = get_json(WEATHER_URL, {
            "latitude": latitude, "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,apparent_temperature,precipitation,weather_code,surface_pressure,cloud_cover,is_day",
            "daily": "sunrise,sunset,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "wind_speed_unit": "kmh", "timezone": "auto", "forecast_days": 1})
        current = weather.get("current", {})
        daily = weather.get("daily", {})
        if current.get("temperature_2m") is not None:
            sunrise = (daily.get("sunrise") or [None])[0]
            sunset = (daily.get("sunset") or [None])[0]
            return {"temperature": current.get("temperature_2m"), "feels_like": current.get("apparent_temperature"),
                    "humidity": current.get("relative_humidity_2m"), "wind": current.get("wind_speed_10m"),
                    "precipitation": current.get("precipitation"), "pressure": current.get("surface_pressure"),
                    "clouds": current.get("cloud_cover"), "is_day": current.get("is_day"),
                    "sunrise": sunrise[11:16] if sunrise else None, "sunset": sunset[11:16] if sunset else None,
                    "temp_max": (daily.get("temperature_2m_max") or [None])[0],
                    "temp_min": (daily.get("temperature_2m_min") or [None])[0],
                    "rain_chance": (daily.get("precipitation_probability_max") or [None])[0],
                    "weather_description": WEATHER_CODES.get(current.get("weather_code"), "Unknown"),
                    "timezone": weather.get("timezone", "Unavailable")}
    except Exception as e:
        print(f"Open-Meteo failed, trying backup: {e}")
    try:
        backup = get_json(f"https://wttr.in/{city_name}?format=j1", {})
        cond = backup["current_condition"][0]
        return {"temperature": float(cond.get("temp_C")), "feels_like": float(cond.get("FeelsLikeC")),
                "humidity": float(cond.get("humidity")), "wind": float(cond.get("windspeedKmph")),
                "precipitation": float(cond.get("precipMM", 0)),
                "weather_description": cond.get("weatherDesc", [{}])[0].get("value", "Unknown"),
                "timezone": "Asia/Kolkata"}
    except Exception as e:
        raise ValueError(f"Both weather APIs failed: {e}")

def get_aqi(latitude, longitude):
    try:
        result = get_json(AQI_URL, {"latitude": latitude, "longitude": longitude,
                                    "current": "us_aqi,pm2_5,pm10", "timezone": "auto"})
        current = result.get("current", {})
        return {"aqi": current.get("us_aqi"), "pm25": current.get("pm2_5"), "pm10": current.get("pm10")}
    except Exception:
        return {"aqi": None, "pm25": None, "pm10": None}

def aqi_label(aqi):
    if aqi is None: return "Unavailable"
    if aqi <= 50: return "Good"
    if aqi <= 100: return "Moderate"
    if aqi <= 150: return "Unhealthy for Sensitive"
    if aqi <= 200: return "Unhealthy"
    if aqi <= 300: return "Very Unhealthy"
    return "Hazardous"

def get_city_data(city):
    city = (city or "").strip()
    if not city:
        return None, "Please enter a city name."
    key = city.casefold()
    now = time.time()
    cached = CITY_CACHE.get(key)
    if cached and now - cached["time"] < CACHE_DURATION:
        return cached["data"], None
    try:
        place = find_place(city)
        if not place:
            return None, f"City not found: {city}"
        lookup = place["name"].casefold()
        population = CITY_DATA.get(lookup, {}).get("population") or place.get("population")
        info = CITY_INFO.get(lookup) or make_fallback_info(place)
        data = {"name": place["name"], "city": place["name"], "country": place["country"],
                "country_code": place["country_code"], "latitude": place["latitude"],
                "longitude": place["longitude"], "timezone": place["timezone"],
                "temperature": None, "feels_like": None, "humidity": None, "wind": None,
                "precipitation": None, "pressure": None, "clouds": None, "sunrise": None,
                "sunset": None, "temp_max": None, "temp_min": None, "rain_chance": None,
                "aqi": None, "pm25": None, "pm10": None, "aqi_label": "Unavailable",
                "weather_description": "Weather temporarily unavailable", "weather_error": None,
                "population": population, "population_year": 2011 if lookup in CITY_DATA else None,
                "info": info}
        try:
            data.update(get_weather(place["latitude"], place["longitude"], place["name"]))
        except (requests.RequestException, ValueError, TypeError) as error:
            data["weather_error"] = str(error)
        data.update(get_aqi(place["latitude"], place["longitude"]))
        data["aqi_label"] = aqi_label(data.get("aqi"))
        CITY_CACHE[key] = {"time": now if data["temperature"] is not None else now - 270, "data": data}
        return data, None
    except requests.HTTPError as error:
        status = error.response.status_code if error.response is not None else 0
        if status == 429:
            return None, "Service is busy. Please try again shortly."
        return None, "Could not retrieve city information."
    except requests.RequestException:
        return None, "Could not connect to the city service."
    except (ValueError, KeyError, TypeError):
        return None, "City information could not be processed."

def number(value):
    try:
        return None if value is None else float(value)
    except (TypeError, ValueError):
        return None

def make_comparison(city1, city2):
    rows = []
    parameters = [("Temperature", "temperature", "°C"), ("Feels Like", "feels_like", "°C"),
                  ("Humidity", "humidity", "%"), ("Wind Speed", "wind", "km/h"),
                  ("Precipitation", "precipitation", "mm"), ("Cloud Cover", "clouds", "%"),
                  ("Pressure", "pressure", "hPa"), ("Air Quality Index (AQI)", "aqi", ""),
                  ("Population", "population", "people")]
    for label, key, unit in parameters:
        a, b = number(city1.get(key)), number(city2.get(key))
        if a is None or b is None:
            continue
        whole = key in ("population", "aqi", "clouds", "humidity")
        rows.append({"parameter": label, "unit": unit,
                     "city1_value": int(a) if whole else round(a, 1),
                     "city2_value": int(b) if whole else round(b, 1),
                     "difference": int(abs(a-b)) if whole else round(abs(a-b), 1)})
    return rows

def make_insights(city1, city2):
    insights = []
    parameters = [("🌡️", "Temperature", "temperature", "°C"), ("💧", "Humidity", "humidity", "%"),
                  ("💨", "Wind Speed", "wind", "km/h"), ("🌧️", "Precipitation", "precipitation", "mm"),
                  ("😷", "AQI", "aqi", ""), ("👥", "Population", "population", "people")]
    for icon, label, key, unit in parameters:
        a, b = number(city1.get(key)), number(city2.get(key))
        if a is None or b is None:
            continue
        difference = abs(a-b)
        if difference < 0.05:
            message = f"{label} is almost the same in both cities."
        elif key == "aqi":
            cleaner = city2["name"] if a > b else city1["name"]
            message = f"{cleaner} has cleaner air. AQI difference is {difference:,.0f}."
        elif a > b:
            message = f"{city1['name']} has higher {label.lower()} than {city2['name']} by {difference:,.1f} {unit}."
        else:
            message = f"{city2['name']} has higher {label.lower()} than {city1['name']} by {difference:,.1f} {unit}."
        insights.append({"icon": icon, "title": label, "text": message})
    return insights

PURPOSES = {"education": ("🎓", "Education", "edu"), "job": ("💼", "Job", "job"),
            "tourism": ("✈️", "Tourism", "tour"), "living": ("🏠", "Living", "live")}

def money(value):
    return "Rs {:,}".format(value) if isinstance(value, (int, float)) else value

def purpose_rows(city1, city2, purpose):
    i1, i2 = city1.get("info"), city2.get("info")
    if not i1 or not i2:
        return []
    if purpose == "education":
        fields = [("🎓 Education Score", "edu", "/10"), ("🏫 Top Colleges", "colleges", ""),
                  ("🛏️ PG / Hostel Rent", "pg", "/month"), ("💰 Student Monthly Cost", "student", "/month"),
                  ("🗣️ Language", "lang", ""), ("🛡️ Safety Score", "safety", "/10")]
    elif purpose == "job":
        fields = [("💼 Job Score", "job", "/10"), ("🏢 Top Companies / Sectors", "companies", ""),
                  ("💵 Average Salary", "salary", ""), ("🏠 1BHK Rent", "rent", "/month"),
                  ("🚇 Metro", "metro", ""), ("💰 Monthly Living Cost", "cost", "/month")]
    elif purpose == "tourism":
        fields = [("✈️ Tourism Score", "tour", "/10"), ("📍 Famous Places", "places", ""),
                  ("🍽️ Famous Food", "food", ""), ("📅 Best Time to Visit", "best", ""),
                  ("💰 2-Day Trip Cost (approx)", "trip", ""), ("👥 Crowd", "crowd", "")]
    else:
        fields = [("🏠 Living Score", "live", "/10"), ("🏠 1BHK Rent", "rent", "/month"),
                  ("💰 Monthly Living Cost", "cost", "/month"), ("🚇 Metro", "metro", ""),
                  ("🛡️ Safety Score", "safety", "/10"), ("🗣️ Language", "lang", "")]
    rows = []
    for label, key, suffix in fields:
        v1, v2 = i1.get(key), i2.get(key)
        if key in ("pg", "student", "rent", "cost", "trip"):
            v1, v2 = money(v1), money(v2)
        rows.append({"label": label, "v1": f"{v1}{suffix}", "v2": f"{v2}{suffix}"})
    return rows

def make_verdict(city1, city2, purpose):
    icon, label, key = PURPOSES.get(purpose, PURPOSES["education"])
    i1, i2 = city1.get("info"), city2.get("info")
    s1, s2 = i1[key], i2[key]
    if s1 == s2:
        text = f"Both cities are equally good for {label.lower()} with a score of {s1}/10."
    else:
        winner, loser = (city1, city2) if s1 > s2 else (city2, city1)
        text = (f"For {label.lower()}, {winner['name']} is the better choice with a score of {max(s1,s2)}/10, "
                f"compared to {loser['name']} at {min(s1,s2)}/10.")
    return {"title": f"{icon} Final Verdict: {label}", "text": text}

@app.route("/")
def home():
    return render_template("index.html", purpose="education", cities=sorted(CITY_INFO.keys()))

@app.route("/compare", methods=["GET", "POST"])
def compare():
    if request.method == "GET":
        return render_template("index.html", purpose="education", cities=sorted(CITY_INFO.keys()))
    name1 = request.form.get("city1", "").strip()
    name2 = request.form.get("city2", "").strip()
    purpose = request.form.get("purpose", "education")
    if purpose not in PURPOSES:
        purpose = "education"
    common = dict(purpose=purpose, cities=sorted(CITY_INFO.keys()), city_input1=name1, city_input2=name2)
    if not name1 or not name2:
        return render_template("index.html", error="Please enter both city names.", **common)
    if name1.casefold() == name2.casefold():
        return render_template("index.html", error="Please enter two different cities.", **common)
    city1, error = get_city_data(name1)
    if error:
        return render_template("index.html", error=error, **common)
    city2, error = get_city_data(name2)
    if error:
        return render_template("index.html", error=error, **common)
    return render_template("index.html", city1=city1, city2=city2,
                           comparison=make_comparison(city1, city2),
                           insights=make_insights(city1, city2),
                           purpose_rows=purpose_rows(city1, city2, purpose),
                           verdict=make_verdict(city1, city2, purpose), **common)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

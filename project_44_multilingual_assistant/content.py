"""Small, review-required bilingual reference pack; all text is illustrative."""
CONTENT_PACK_VERSION = "0.1.0"
LANGUAGES = ("am", "om")

# These are draft translations for engineering demonstration, not approved guidance.
# A qualified local-language/public-health reviewer must approve content before any use.
CONTENT = [
    {
        "id": "visit-preparation",
        "topic": "service_navigation",
        "language": "en",
        "title": "Preparing for a health-facility visit",
        "text": "For a routine visit, contact the health facility or health extension worker first to confirm local service availability and any documents to bring.",
        "source": "Synthetic service-navigation reference; not an official health directive.",
        "review_status": "review_required",
    },
    {
        "id": "urgent-escalation",
        "topic": "safety_escalation",
        "language": "en",
        "title": "When someone may need urgent help",
        "text": "If someone appears to be in immediate danger or has a severe health problem, do not rely on this assistant. Seek urgent help from the nearest health facility or the locally designated emergency service.",
        "source": "Synthetic safety escalation statement; local emergency pathway must be verified.",
        "review_status": "review_required",
    },
    {
        "id": "privacy",
        "topic": "privacy",
        "language": "en",
        "title": "Protecting personal information",
        "text": "Do not enter names, phone numbers, patient identifiers, photographs, test results, or other personal health information into this demonstration.",
        "source": "Project privacy rule.",
        "review_status": "approved_for_demo",
    },
    {
        "id": "visit-preparation",
        "topic": "service_navigation",
        "language": "am",
        "title": "ወደ ጤና ተቋም ለመሄድ ዝግጅት",
        "text": "ለመደበኛ ጉብኝት፣ የአካባቢውን አገልግሎት መኖርና የሚያስፈልጉ ሰነዶችን ለማረጋገጥ ከጤና ተቋሙ ወይም ከጤና ኤክስቴንሽን ባለሙያ ጋር ቀድመው ይገናኙ።",
        "source": "ለሙከራ የተዘጋጀ የአገልግሎት መረጃ፤ ይፋዊ የጤና መመሪያ አይደለም።",
        "review_status": "review_required",
    },
    {
        "id": "urgent-escalation",
        "topic": "safety_escalation",
        "language": "am",
        "title": "አስቸኳይ እርዳታ ሊያስፈልግ ሲችል",
        "text": "አንድ ሰው በአስቸኳይ አደጋ ላይ እንዳለ ወይም ከባድ የጤና ችግር እንዳለበት ከታየ፣ በዚህ ረዳት ላይ ብቻ አይመኑ። ወደ ቅርብ ጤና ተቋም ወይም በአካባቢው ወደተመደበው የአስቸኳይ እርዳታ አገልግሎት ይሂዱ።",
        "source": "ለሙከራ የተዘጋጀ የደህንነት መልዕክት፤ የአካባቢው የአስቸኳይ መንገድ መረጋገጥ አለበት።",
        "review_status": "review_required",
    },
    {
        "id": "privacy",
        "topic": "privacy",
        "language": "am",
        "title": "የግል መረጃን መጠበቅ",
        "text": "በዚህ ማሳያ ውስጥ ስም፣ ስልክ ቁጥር፣ የታካሚ መለያ፣ ፎቶ፣ የምርመራ ውጤት ወይም ሌላ የግል የጤና መረጃ አያስገቡ።",
        "source": "የፕሮጀክቱ የግላዊነት ደንብ።",
        "review_status": "approved_for_demo",
    },
    {
        "id": "visit-preparation",
        "topic": "service_navigation",
        "language": "om",
        "title": "Dhaqna fayyaa daawwachuuf qophaa'uu",
        "text": "Daawwannaa idilee dura, tajaajilli jiruufi sanadoonni barbaachisan maal akka ta'an mirkaneeffachuuf buufata fayyaa yookaan hojjetaa ekisteenshinii fayyaa naannoo qunnamaa.",
        "source": "Odeeffannoo tajaajilaaf fakkeenya qophaa'e; qajeelfama fayyaa mootummaa miti.",
        "review_status": "review_required",
    },
    {
        "id": "urgent-escalation",
        "topic": "safety_escalation",
        "language": "om",
        "title": "Yeroo gargaarsi ariifachiisaa barbaachisu",
        "text": "Namni tokko balaa ariifachiisaa keessa jiraachuu yookaan rakkoo fayyaa cimaa qabaachuu yoo fakkaate, gargaarsa kana qofa irratti hin hirkatiinaa. Buufata fayyaa dhihoo jiru yookaan tajaajila balaa ariifachiisaa naannootiin murtaa'e irraa gargaarsa hatattamaa barbaadaa.",
        "source": "Ergaa nageenyaa fakkeenyaaf qophaa'e; karaa balaa ariifachiisaa naannoo mirkaneessuun barbaachisaadha.",
        "review_status": "review_required",
    },
    {
        "id": "privacy",
        "topic": "privacy",
        "language": "om",
        "title": "Odeeffannoo dhuunfaa eeguu",
        "text": "Fakkeenya kana keessatti maqaa, lakkoofsa bilbilaa, eenyummaa dhukkubsataa, suuraa, bu'aa qorannoo yookaan odeeffannoo fayyaa dhuunfaa hin galchinaa.",
        "source": "Seera iccitii pirojektii.",
        "review_status": "approved_for_demo",
    },
]

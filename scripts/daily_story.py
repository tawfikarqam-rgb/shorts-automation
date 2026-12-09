import datetime, json, os, re
from pathlib import Path

# High-retention, fact-grounded local story library. Keep history and business pools separate.
# Each script opens with a curiosity gap, delivers a clear payoff, and avoids presenting
# disputed explanations as proven facts.
history_stories = [
    ("The Roman Concrete That Heals Itself",
     "Some Roman harbor structures have survived seawater for nearly two thousand years. Why? Researchers studying Roman concrete found that its ingredients and chemistry differ from many modern mixes. Lime-rich chunks can help reactions continue when cracks form, potentially sealing tiny fractures. It is not magic, and not every Roman structure lasted—but ancient builders created a material whose durability scientists are still studying.",
     "Roman concrete ancient harbor;Roman Pantheon concrete;ancient Roman harbor ruins"),
    ("The War Australia Lost to Emus",
     "In 1932, Australian farmers faced huge flocks of emus damaging crops. Soldiers were sent with machine guns to help, but the birds scattered, moved quickly, and proved difficult to control. The operation became known as the Great Emu War. It was not a formal war between countries, but a real pest-control effort that became famous for its awkward results.",
     "Great Emu War 1932 Australia;emu flock Western Australia;Australian wheat field 1930s"),
    ("The City Buried by a Volcano—and Preserved",
     "When Mount Vesuvius erupted in AD 79, ash and volcanic material buried Pompeii. The disaster killed residents, but it also preserved buildings, wall paintings, shops, and even graffiti. Archaeologists can read ordinary messages scratched into walls, from political slogans to jokes and advertisements. Pompeii is more than a frozen disaster: it offers an unusually intimate glimpse into everyday Roman life.",
     "Pompeii preserved Roman street;Pompeii ancient graffiti wall;Mount Vesuvius Pompeii ruins"),
    ("The Viking Colony That Vanished from Greenland",
     "Norse settlers established communities in Greenland around a thousand years ago and survived there for centuries. Eventually, their settlements disappeared. Climate shifts, changing trade, economic pressures, and relations with Inuit communities may all have mattered, but historians do not have one definitive explanation. The mystery is not that Vikings suddenly vanished overnight—it is how a society adapted for generations and then failed to endure.",
     "Norse Greenland settlement ruins;Hvalsey church Greenland;Viking Greenland archaeological site"),
    ("The Wave of Molasses That Hit Boston",
     "In 1919, a huge storage tank burst in Boston and sent a wave of molasses through nearby streets. The sticky flood damaged buildings and killed 21 people. It sounds like a cartoon disaster, but it was deadly and led to years of legal disputes. The lesson is grim: industrial accidents can happen when engineering, inspection, and public safety fail—not only when the hazard looks dangerous.",
     "Boston Molasses Flood 1919 historical photograph;North End Boston 1919;molasses storage tank historical"),
    ("The Ancient Computer Pulled from the Sea",
     "A shipwreck near the Greek island of Antikythera yielded a corroded lump that looked like scrap metal. Inside were precisely arranged gears. Researchers eventually found that the device could track astronomical cycles and predict eclipses. Built more than two thousand years ago, it was far more sophisticated than many people expect from the ancient world. It did not do everything a modern computer does—but it changed the history of technology.",
     "Antikythera mechanism gears;Antikythera shipwreck archaeology;ancient Greek astronomy mechanism"),
    ("The Fake Fossil That Fooled Scientists",
     "For decades, the Piltdown Man discovery was presented as evidence of an important missing link in human evolution. In 1953, scientific tests showed the remains were a forgery made from a human skull and an orangutan jaw, with teeth altered to look ancient. The case embarrassed researchers, but it also became a lesson in science: extraordinary claims need independent testing, especially when evidence fits what people already want to believe.",
     "Piltdown Man fossil reconstruction;early human evolution fossil museum;British Museum paleoanthropology"),
    ("The Olympic Marathon That Turned into Chaos",
     "The 1904 Olympic marathon in St. Louis was a bizarre endurance race. Runners faced heat, dust, and poor conditions; one leading competitor received a car ride for part of the route before returning to the race, while another runner became seriously ill after taking a dangerous mixture. The event is remembered as a sporting farce, but it also helped show why endurance races need clear rules, medical planning, and reliable course supervision.",
     "1904 Olympic marathon St Louis;1904 Summer Olympics runners;historic Olympic marathon photograph"),
    ("Why an Ancient Army Terracotta Soldiers Look Different",
     "Thousands of life-sized terracotta soldiers guard the tomb complex of China's first emperor, Qin Shi Huang. Their faces and hairstyles vary, giving the impression of a vast army of individuals. Scholars debate how much reflects real portraiture versus standardized workshop production. What is clear is the scale: the figures required enormous organization, skilled labor, and a state capable of coordinating work on a breathtaking level.",
     "Terracotta Army Qin Shi Huang;Terracotta Warriors faces closeup;Xi'an terracotta army excavation"),
    ("The Medieval Book Nobody Can Read",
     "The Voynich Manuscript is an illustrated book filled with unfamiliar writing, strange plants, and curious diagrams. Researchers have proposed ciphers, invented languages, and other explanations, but no interpretation has achieved broad acceptance. It is tempting to call it alien or magical, yet there is no evidence for that. The real puzzle is more interesting: a physical historical book exists, but its text remains undeciphered.",
     "Voynich manuscript pages;Voynich manuscript botanical illustration;medieval manuscript closeup"),
    ("The Radio Signal That Lasted 72 Seconds",
     "In 1977, a radio telescope detected a strong, narrowband signal from space that lasted about 72 seconds. An astronomer marked the printout with the word 'Wow!' The signal was never confirmed again, so scientists cannot say it came from aliens. It remains unexplained, not proof of extraterrestrial life. The distinction matters: a strange observation can be exciting without proving the most dramatic theory.",
     "Wow signal original printout;Big Ear radio telescope;radio telescope night sky"),
    ("The Ship Found Drifting Without Its Crew",
     "In 1872, the merchant ship Mary Celeste was found adrift in the Atlantic with no crew aboard. Much of its cargo remained, and there was no confirmed sign of a violent struggle. The lifeboat was missing. Over time, theories multiplied, but none has been proven to explain exactly what happened. The mystery endures partly because the evidence is incomplete—and incomplete evidence leaves room for stories to grow.",
     "Mary Celeste historic sailing ship;19th century merchant ship Atlantic;Mary Celeste archival illustration"),
    ("The Desert Drawings Best Seen from the Sky",
     "Across Peru's Nazca Desert are enormous lines and figures made by clearing away dark stones to reveal lighter ground. Some depict animals, while others form long geometric patterns. Many can be appreciated best from above. Researchers connect them to ritual landscapes and water-related beliefs, but their exact purposes varied or remain debated. Their scale is astonishing, yet the people who made them did not need aircraft to create them.",
     "Nazca Lines hummingbird aerial;Nazca Lines Peru desert;Nazca geoglyph spider"),
    ("The Colony That Left One Strange Word",
     "In 1587, English settlers established a colony on Roanoke Island. When a later expedition returned, the settlement was deserted. The word 'CROATOAN' had been carved into a post, but there was no definitive record of what happened to everyone. Some settlers may have joined nearby Indigenous communities. The evidence does not prove a single dramatic ending, which is why the Lost Colony still fascinates historians.",
     "Roanoke colony historical illustration;Roanoke Island North Carolina map;Elizabethan sailing ship"),
]

business_stories = [
    ("Coca-Cola Changed Its Formula—and Customers Revolted",
     "In 1985, Coca-Cola replaced its original formula with New Coke after taste tests suggested people preferred a sweeter version. The reaction was intense: many customers wanted the old drink back. The company restored the original as Coca-Cola Classic months later. The episode shows why a product decision cannot rely on taste tests alone. Habit, identity, nostalgia, and the feeling of being heard can matter just as much.",
     "New Coke 1985 can;classic Coca-Cola bottles vintage;1980s Coca-Cola advertising"),
    ("The Phone Giant That Missed the Smartphone Shift",
     "Nokia once dominated mobile phones around the world. But when smartphones changed what customers expected—touchscreens, apps, and flexible software—the company struggled to respond quickly enough. Its decline had several causes, not one bad decision, but the shift exposed a brutal business truth: leadership in yesterday's market does not guarantee leadership tomorrow. Companies must keep adapting even when their current product seems unbeatable.",
     "Nokia classic mobile phone;early touchscreen smartphone;mobile phone store evolution"),
    ("How LEGO Nearly Ran Out of Bricks",
     "LEGO became famous for its colorful building bricks, but in the early 2000s the company faced serious financial trouble after expanding into too many activities and products. It refocused on its core building system, improved operations, and made choices more carefully. The turnaround was not simply about selling more toys; it involved understanding what customers valued and controlling complexity. Growth can hurt a company when it loses sight of its strengths.",
     "LEGO classic bricks colorful;LEGO factory production;LEGO building sets shelves"),
    ("Kodak Invented a Digital Camera—Then Hesitated",
     "Kodak engineer Steven Sasson built an early self-contained digital camera prototype in 1975. Kodak had helped create the technology, yet the company later struggled as digital photography transformed its film business. It is too simple to say leaders ignored one invention; Kodak did invest in digital, but replacing a profitable core business was difficult. The case shows how a company can understand a new technology and still struggle to adapt its business model.",
     "Steven Sasson early digital camera;Kodak film camera vintage;digital photography transition"),
    ("Netflix Offered to Sell to Blockbuster",
     "Netflix co-founder Reed Hastings has said Netflix proposed a partnership or sale to Blockbuster in 2000, when Netflix was still small. Blockbuster did not take the opportunity, and streaming later transformed how people watched entertainment. The story is often simplified into one foolish meeting, but the deeper point is that business models change: late fees and physical stores once mattered, while convenient digital access became increasingly important.",
     "Netflix DVD envelope vintage;Blockbuster video store 2000s;streaming television remote"),
    ("The Startup That Sold a Blood-Test Dream",
     "Theranos promised to run many medical tests using only a tiny amount of blood. The promise attracted major investors and attention, but investigations found that the technology could not reliably deliver what the company claimed. Its founder was later convicted of fraud. The story is not a warning against ambitious science; it is a warning that impressive presentations and famous supporters are not substitutes for independently verified results.",
     "Theranos laboratory blood testing;medical laboratory testing equipment;Silicon Valley startup office"),
    ("Why Costco Keeps Its Hot Dog So Cheap",
     "Costco is famous for keeping its food-court hot dog and soda combo at a low price for decades. The item is not just a snack; it reinforces the store's value image and gives members a memorable reason to feel they are getting a deal. The exact financial contribution is not the whole story. Sometimes a product helps a business by strengthening loyalty and trust, not by maximizing its own margin.",
     "Costco food court hot dog combo;warehouse club shopping carts;Costco warehouse exterior"),
    ("The Vacuum Cleaner Built from 5,000 Prototypes",
     "James Dyson developed bagless vacuum technology after becoming frustrated with how conventional vacuum bags clogged. He has described making thousands of prototypes before bringing a successful design to market. The number is often repeated as a symbol of persistence, but the useful lesson is more specific: repeated experiments only help when each one teaches you something. Testing, measuring, and improving can turn a frustrating problem into a product people will pay for.",
     "James Dyson bagless vacuum prototype;vacuum cleaner engineering prototype;Dyson vacuum product design"),
    ("Why De Beers Helped Make Diamonds a Symbol of Love",
     "Diamonds have not always been the automatic choice for engagement rings. In the twentieth century, diamond marketing helped link the stone with romance, commitment, and permanence. The famous slogan 'A Diamond Is Forever' became part of that cultural story. Advertising did not create love, of course, but it helped shape what many buyers came to expect. Marketing can influence not only which product people buy, but what the product means to them.",
     "vintage diamond engagement ring advertisement;diamond cutting workshop;diamond jewelry display"),
    ("Nintendo Started with Playing Cards",
     "Nintendo did not begin as a video-game company. Founded in Japan in 1889, it originally produced handmade playing cards. Over time it explored other businesses before becoming a global name in games. Its history is a reminder that companies can reinvent themselves over generations. The trick is not to change randomly; it is to notice new opportunities and build capabilities that fit the customers and market of the time.",
     "Nintendo hanafuda playing cards;Nintendo retro game console;Nintendo video game history"),
    ("The Fast-Food Trick That Scaled a Small Restaurant",
     "McDonald's global growth was not just about a popular burger. The company refined a repeatable restaurant system, standardized processes, and expanded through franchising. A consistent customer experience made it easier to grow across locations. Scaling a business means turning what works in one place into a process other people can repeat—without letting quality collapse. A great product helps, but a repeatable operating system is what makes expansion possible.",
     "early McDonalds restaurant historic;fast food kitchen assembly line;McDonalds restaurant franchise"),
    ("The Retailer That Tried to Stop Discounting",
     "JCPenney changed its pricing strategy in 2012, moving away from frequent coupons and sales toward everyday pricing. Many shoppers were used to discounts and reacted poorly; sales fell, and the company later returned to more promotions. The lesson is not that discounts are always good. It is that customer habits are part of a business model. Changing prices also changes the experience customers believe they are buying.",
     "JCPenney department store vintage;retail sale coupons;department store checkout"),
    ("WeWork's Billion-Dollar Image Problem",
     "WeWork grew by renting office space and offering flexible work environments, but its valuation soared far beyond what its underlying economics could comfortably support. When investors scrutinized its finances, governance, and growth assumptions, confidence collapsed and its planned 2019 IPO was withdrawn. The story shows that a powerful brand and a big market narrative cannot replace sustainable unit economics, transparent leadership, and a business model that works beyond fundraising.",
     "WeWork coworking office interior;shared office workspace;WeWork office building sign"),
    ("Why Free Apps Still Need a Business Model",
     "A free app can attract millions of users and still lose money. Servers, support, development, and marketing all cost something, while only some users may pay. Successful freemium businesses make the free product useful but offer paid features that solve a meaningful extra problem. The key question is not only 'How many people signed up?' It is 'Can the business serve and retain customers at a cost the revenue can support?'",
     "mobile app subscription pricing screen;software team analytics dashboard;SaaS customer retention chart"),
]


# Newly researched additions (November 2026). Keep scripts self-contained and cautious:
# current-event claims are limited to facts supported by reputable reporting or official sources.
history_stories.extend([
    ("The WWII Bomber That Crashed With No Crew Aboard",
     "On November 23, 1944, a damaged American B-17 Flying Fortress came down in a field in Belgium with nobody aboard. Soldiers who inspected it found the engines still running and the crew missing. The story became known as the Phantom Fortress. Later accounts said the crew had set the aircraft on autopilot and parachuted out, but details in the surviving reports do not perfectly match. The remarkable landing was real enough to investigate; the mystery grew as versions of the story changed.",
     "Phantom Fortress B-17 Belgium 1944;B-17 Flying Fortress WWII;91st Bombardment Group B-17"),
    ("The 400-Year-Old Lock Finally Opened",
     "A brass combination lock recovered from the wreck of the merchant ship Ann Francis, which sank off Wales in 1583, resisted researchers for centuries. Modern imaging helped specialists study its tiny internal mechanism and work out a four-letter combination: ANCE. The letters have not produced a confirmed explanation of what the lock protected. It is a remarkable meeting of archaeology and technology: a small everyday object preserved a puzzle across four hundred years.",
     "Ann Francis shipwreck Elizabethan lock;16th century brass combination lock;micro CT scan antique lock"),
    ("Egypt's 2,600-Year-Old Structure Found Beneath the Delta",
     "At ancient Buto in Egypt's Nile Delta, researchers used satellite radar and electrical-resistivity methods to investigate a large buried structure beneath the ground. The remains are estimated to be about 2,600 years old and measure roughly 128 by 62 metres. The discovery does not mean an entire city suddenly appeared from space. It shows how remote sensing can guide archaeologists toward buried places before excavation begins—and how much of ancient Egypt may still lie hidden.",
     "Tell el Fara'in Buto Egypt archaeology;Egypt satellite archaeology radar;ancient Egyptian Wadjet temple"),
    ("The 4,700-Year-Old Shipwreck That Rewrites Trade History",
     "Off Turkey's Mediterranean coast, archaeologists identified a shipwreck that may date to between 2700 and 2400 BC. More than thirty ceramic jars and three stone anchors were recovered, while the wooden hull has not survived. The pottery suggests links between the Levant, Egypt, and Anatolia during the Early Bronze Age. Researchers are still studying residues inside some containers, so the ship's exact cargo remains uncertain. Even without its wood, the wreck offers a rare glimpse of trade in the age of the pyramids.",
     "Kekova 4700 year old shipwreck;Early Bronze Age ceramic jars;underwater archaeology Turkey"),
    ("A Drought Revealed a Lost Roman City",
     "When water levels fall, landscapes can reveal structures hidden for centuries. Recent drought conditions in Europe exposed remains associated with a lost Roman settlement, bringing ancient walls and traces of urban life back into view. Such discoveries need careful identification: a visible ruin is not automatically a newly found city, and archaeologists compare maps, materials, and historical records before naming a site. The striking lesson is that climate can uncover the past while also threatening the archaeological remains it exposes.",
     "drought revealed Roman city Europe 2026;Roman ruins exposed drought;ancient Roman city aerial"),
    ("The Viking Hoard Hiding a Rare St Olaf Coin",
     "A Viking-age hoard can reveal more than how much wealth one person buried. A recently highlighted find included a rare coin associated with St Olaf, a Norwegian king later remembered as a saint. Coins travelled across borders, carrying rulers' names, religious symbols, and evidence of trade. A single unusual piece can help researchers trace connections between communities that left few written records. The hoard's full meaning depends on its archaeological context, not just the treasure's market value.",
     "Viking hoard St Olaf rare coin;Viking silver hoard archaeology;medieval Norwegian coin"),
    ("The WWII Ship Still Holding 1,500 Tons of Explosives",
     "The American cargo ship SS Richard Montgomery sank in the Thames Estuary in 1944 with a huge cargo of munitions still aboard. In November 2026, engineers removed its three exposed masts as part of ongoing efforts to reduce risks around the wreck. The operation did not remove the explosives: officials have continued to monitor the dangerous site. It is an unsettling reminder that the Second World War has left hazards beneath the water, even close to busy modern communities.",
     "SS Richard Montgomery wreck Thames;Richard Montgomery mast removal 2026;Thames Estuary WWII shipwreck"),
    ("The Roman Cup That Made Water Look Like Magic",
     "Some ancient Roman glass changes colour depending on how light passes through it. The famous Lycurgus Cup can appear green in reflected light and reddish when light shines through it. Researchers link the effect to tiny particles of gold and silver embedded in the glass. It was not electricity or a hidden lamp: Roman craftspeople created an optical effect through remarkable control of materials. The cup shows how sophisticated ancient manufacturing could be.",
     "Lycurgus Cup Roman glass red green;Roman dichroic glass museum;ancient Roman glass closeup"),
    ("The Castle Hidden Inside Another Castle",
     "In parts of medieval Europe, later builders expanded fortifications around older strongholds. Archaeologists have recently highlighted a castle complex where one defensive structure was effectively concealed within another. These layered buildings are physical records of changing power: a new ruler might strengthen, replace, or enclose an earlier fortress rather than erase it. The exact story depends on the site, but the visual twist is irresistible—what looks like one castle can contain several centuries of conflict and construction.",
     "medieval castle hidden inside castle archaeology;European layered castle walls;medieval fortress aerial"),
    ("The Mysterious Moai That Emerged Again",
     "The giant stone figures of Rapa Nui, often called Easter Island, are known around the world. Recent reports described a moai becoming visible again in a changing landscape, drawing attention to how these monuments are affected by erosion, water, and shifting ground. The statues were created by the island's Polynesian communities, and their history is tied to complex social and ceremonial traditions. Avoid the myth that outsiders built them: the moai are a remarkable achievement of Rapa Nui people.",
     "Rapa Nui moai statue landscape;Easter Island moai archaeology;moai statue coastal erosion"),
    ("The Jordan Valley Site That May Rewrite Human Migration",
     "A site called 'Ubeidiya in the Jordan Valley has been dated to about 1.9 million years ago, older than researchers previously thought. Scientists combined several dating methods, including analysis of buried rocks, fossil shells, and ancient magnetic-field records. The site contains stone tools and animal fossils, making it important evidence for early human movement beyond Africa. Researchers say the revised age may point to earlier or overlapping migration waves—but it does not identify exactly which human species made every tool.",
     "Ubeidiya archaeological site Jordan Valley;1.9 million year old stone tools;early human migration excavation"),
    ("The 1583 Shipwreck That Kept Its Secrets",
     "The merchant ship Ann Francis sank off the coast of Wales in 1583, carrying objects that have survived underwater for more than four centuries. Among them was a small brass combination lock that researchers recently studied with modern scanning methods. The lock's letters have been decoded, but what they were meant to secure is still unknown. Shipwreck archaeology is often like this: technology can reveal how an object worked, while the people who used it remain just out of reach.",
     "Ann Francis 1583 shipwreck archaeology;Elizabethan merchant shipwreck artifacts;Tudor brass artifacts"),
    ("The Ancient City That Was Bigger Than Its Ruins Suggested",
     "Archaeologists increasingly use satellite images, ground surveys, and geophysical instruments to map settlements without digging everywhere. At sites across the ancient world, these tools can reveal buried streets, walls, and buildings extending beyond the ruins visible above ground. A large outline is only the beginning: teams still need excavation and dating to understand what the structures were and when people used them. The new frontier of archaeology is not just finding lost cities—it is learning how to see beneath the soil responsibly.",
     "archaeological geophysical survey buried city;ground penetrating radar ancient ruins;ancient city excavation aerial"),
    ("Why the Nazca Lines Survived for Centuries",
     "Peru's Nazca Lines are enormous designs made by removing dark surface stones to expose lighter soil underneath. Their preservation is partly due to the region's exceptionally dry climate and limited vegetation, although weather and human activity still pose risks. New imaging methods continue to help researchers identify figures and map the landscape. The lines were made by people on the ground, not by aircraft or visitors from space. Their true achievement is the planning and cultural knowledge behind them.",
     "Nazca Lines Peru aerial;Nazca geoglyph desert preservation;Nazca Lines archaeological survey"),
])

business_stories.extend([
    ("The AI Spending Boom That Started Scaring Investors",
     "The companies building artificial intelligence need enormous amounts of computing power, and that means expensive chips, buildings, electricity, and debt. In November 2026, investors became more cautious about whether the returns will justify the spending. That does not mean AI demand has disappeared: construction firms still report strong projects, while lenders are watching weaker developers more closely. The business question is simple but huge: who will earn enough from AI to pay for the infrastructure being built today?",
     "AI data center construction;GPU server racks;stock market technology trading floor"),
    ("Why an AI Data Center Can Cost Billions",
     "An AI data center is not just a warehouse full of computers. It needs specialized power systems, cooling, backup equipment, networking, land, and highly expensive accelerators. Bank of America research estimated global data-center spending could reach one trillion dollars in 2026 and rise further by 2028. Those are forecasts, not guaranteed outcomes. The opportunity is enormous for builders and equipment suppliers, but the costs create a difficult question: how quickly can customers turn all that computing capacity into revenue?",
     "AI data center power cooling infrastructure;data center server hall;industrial electrical transformers"),
    ("The $36 Billion Egyptian Bank Listing",
     "Banque du Caire began trading on Egypt's stock exchange in November 2026 after an offering worth more than 36.37 billion Egyptian pounds. The sale covered 45 percent of the bank, and the public tranche was reported as 27 times oversubscribed. That made it the largest IPO in the history of Egypt's capital market. An IPO does not guarantee future success, but it can broaden ownership, attract investors, and give a company new scrutiny from public markets.",
     "Banque du Caire IPO EGX November 2026;Egyptian Exchange trading floor;Banque du Caire building"),
    ("Why IFC Put $100 Million Into Banque du Caire",
     "The International Finance Corporation invested 100 million dollars in Banque du Caire's November 2026 IPO for an approximately seven percent stake. The IFC said the investment aims to help the bank expand financing for businesses and households, especially smaller companies. This is more than a headline about a foreign investor buying shares: development institutions often use investments to encourage private-sector lending and economic activity. The real test will be whether more firms can access useful finance and grow.",
     "IFC Banque du Caire investment;small business owner Egypt;Banque du Caire branch"),
    ("The World Bank's $1 Billion Bet on Egypt's Reforms",
     "In November 2026, the World Bank signed a one-billion-dollar financing agreement with Egypt linked to reforms, private-sector participation, and a greener economy. A financing deal is not the same as a billion dollars appearing in every business owner's account. It is a policy and funding program whose impact depends on implementation, conditions, and how projects translate into jobs and investment. The important business question is whether reforms make it easier for private companies to compete, expand, and hire.",
     "World Bank Egypt financing agreement 2026;Egypt business district Cairo;Egypt renewable energy infrastructure"),
    ("Why Builders Are Getting Pickier About AI Projects",
     "The AI data-center boom has created major construction opportunities, but not every project is equally safe. In November 2026, construction giant Skanska said it was becoming more selective, paying closer attention to whether newer developers had the financing and execution ability to finish projects. Demand can be real while individual companies still fail. For suppliers, contractors, and lenders, the lesson is to check who is paying, how the project is funded, and whether the promised facility can actually be delivered.",
     "Skanska data center construction;AI data center building site;construction cranes industrial project"),
    ("The Side Hustle Turning Designs Into Products",
     "Print-on-demand lets a seller upload a design and offer it on shirts, mugs, or posters without buying large amounts of inventory first. A supplier prints and ships an item after a customer orders it. That lowers the upfront stock risk, but it does not make the business effortless: sellers still need original designs, customer service, marketing, and enough margin to cover production and advertising. The real advantage is testing demand before committing money to inventory.",
     "print on demand t shirt production;custom mug printing business;online store product mockups"),
    ("Why Secondhand Shopping Became a Business",
     "Resale businesses turn used clothing, electronics, and household goods into products with a second life. Their appeal can come from lower prices, rare finds, and growing interest in re-use. But a resale operation still needs sourcing, inspection, cleaning, photography, pricing, and reliable delivery. A cheap item is not automatically profitable if it takes too long to prepare or ship. The strongest sellers build trust by showing condition honestly and making the buying process simple.",
     "secondhand clothing thrift store racks;resale business product photography;vintage clothing store"),
    ("The New Business Race: AI Agents for One Industry",
     "Instead of building one AI assistant for everyone, some startups focus on a narrow job in a specific industry—such as processing invoices, reviewing insurance claims, or helping schedule field services. A specialized tool can be easier to measure because it targets one costly workflow. But businesses will only keep paying if the system is accurate, secure, and fits existing operations. The opportunity is not simply replacing workers with chatbots; it is removing repetitive work without creating expensive mistakes.",
     "AI workflow automation business dashboard;industrial operations software;invoice processing office"),
    ("Why AI Companies Need More Than Users",
     "A technology startup can attract millions of users and still struggle to become a durable business. AI services have ongoing costs: computing, data, engineering, security, and customer support. If customers pay less than it costs to serve them, growth can make losses larger rather than smaller. Investors are increasingly asking how a company will turn usage into recurring revenue and positive margins. In the AI economy, attention is valuable—but sustainable unit economics matter more.",
     "AI startup engineers office;cloud computing server infrastructure;software business financial dashboard"),
    ("The Hidden Business Behind Every AI Prompt",
     "When someone sends a prompt to an AI service, computers in a data center process the request and use electricity, cooling, networking, and expensive hardware. At massive scale, small per-request costs add up. Providers try to reduce those costs through more efficient models and better hardware utilization, while customers compare price, speed, and quality. The business behind a simple chat window is an infrastructure operation—and its economics help determine which AI products can survive.",
     "AI inference GPU server racks;data center cooling pipes;AI cloud computing infrastructure"),
    ("Why Small Businesses Are Testing Automation",
     "A small company may not need a complicated AI strategy. It may simply want fewer missed customer messages, faster appointment reminders, or invoices entered without repetitive typing. Automation can save time, but only when the process is clear and exceptions are handled safely. A poorly configured bot can frustrate customers or create costly errors. The best starting point is usually one repetitive task with measurable time savings—not replacing an entire business with software.",
     "small business owner using laptop;customer service automation dashboard;small business invoice workflow"),
    ("The Subscription Trap: When Cheap Software Gets Expensive",
     "A business may sign up for several low-cost software subscriptions, each seeming harmless on its own. Over time, overlapping tools, unused seats, and automatic renewals can create a surprisingly large bill. The answer is not to cancel every subscription; it is to review who uses each tool, what work it replaces, and whether the value exceeds the cost. For software companies, retention depends on proving that customers still need the product after the first month.",
     "SaaS subscription management dashboard;business expense review laptop;software billing analytics"),
    ("The Business Lesson From Companies That Ignore Their Core",
     "A company can grow quickly by adding products, opening new divisions, and chasing every opportunity. But each new activity adds complexity, costs, and management attention. Businesses that lose clarity about their strongest customer promise can become harder to operate and harder to explain. A disciplined strategy asks what the company does unusually well, which customers value it, and what should be stopped. Sometimes the most profitable growth decision is choosing not to expand.",
     "business strategy planning team;company operations warehouse;corporate product portfolio meeting"),
])


# Additional evergreen reviewed stories added to support twice-daily publishing.
# These are deliberately non-breaking, fact-grounded topics; no AI text fallback.
history_stories.extend([
    ("The Printing Press That Changed Europe",
     "In the mid-fifteenth century, Johannes Gutenberg developed a European system for printing books with movable metal type. Printing itself had older roots in East Asia, but Gutenberg's combination of reusable type, ink, and a press helped books be produced in much larger numbers. Ideas could travel farther, and texts became easier to compare and preserve. The change was not instant or universal, but it transformed how knowledge circulated.",
     "Gutenberg printing press reconstruction;15th century movable metal type;early printed book pages"),
    ("The Message Hidden in the Rosetta Stone",
     "The Rosetta Stone carries the same decree in three scripts: hieroglyphic, Demotic, and ancient Greek. Because scholars could read Greek, the inscriptions gave them a crucial way to compare signs and meanings. Jean-François Champollion announced a major breakthrough in deciphering Egyptian hieroglyphs in 1822. The stone did not translate every inscription by itself, but it helped unlock a writing system that had been unreadable to scholars for centuries.",
     "Rosetta Stone British Museum;Egyptian hieroglyphics closeup;Champollion hieroglyphic notes"),
    ("The Lighthouse Lens That Made Light Travel Farther",
     "Before modern electric lamps, lighthouse keepers needed a way to make a modest flame visible over long distances. French physicist Augustin-Jean Fresnel developed a special lens made from concentric rings that could gather and direct light efficiently. Fresnel lenses became a major improvement in maritime navigation. The clever part was not making the flame stronger; it was controlling where its light went.",
     "Fresnel lighthouse lens closeup;historic lighthouse lantern room;Fresnel lens prisms"),
    ("The Cable That Tried to Connect Two Continents",
     "In 1858, a submarine telegraph cable briefly connected North America and Europe, allowing messages to cross the Atlantic far faster than ships. The first cable failed after only a few weeks because its electrical performance and insulation could not withstand the demands placed on it. A more successful cable was laid in 1866. The breakthrough showed that global communication would depend not only on clever ideas, but on engineering that survived the real ocean.",
     "1858 Atlantic telegraph cable illustration;Victorian telegraph operators;transatlantic cable ship"),
    ("The Manuscripts That Survived in Timbuktu",
     "For centuries, scholars and families in Timbuktu preserved handwritten works on law, astronomy, mathematics, history, and religion. The manuscripts reflect West Africa's long intellectual and trading networks, not an isolated outpost cut off from the world. Many collections were kept in private homes and libraries, where heat, dust, conflict, and time created serious preservation challenges. Their survival reminds us that written knowledge has been protected by communities as well as famous institutions.",
     "Timbuktu historic manuscripts;Mali Arabic manuscript pages;Sankore Mosque Timbuktu"),
    ("The Explorer Who Reached the South Pole First",
     "In December 1911, Norwegian explorer Roald Amundsen and his team reached the geographic South Pole ahead of a British expedition led by Robert Falcon Scott. Amundsen's success depended on careful planning, skis, dogs, and lessons learned from Arctic travel. Scott's party reached the pole weeks later but died on the return journey. The race is often told as a contest of bravery, yet preparation, logistics, and adapting equipment to the environment were decisive.",
     "Amundsen South Pole expedition 1911;historic Antarctic tent expedition;Roald Amundsen polar photograph"),
    ("The Ship Trapped in Antarctic Ice",
     "In 1915, Ernest Shackleton's ship Endurance became trapped in Antarctic sea ice and was eventually crushed. The crew escaped onto the ice and later reached Elephant Island; Shackleton and a small group then made a dangerous boat journey to seek help. Remarkably, all members of the expedition survived. Their rescue was not a single miracle moment but a long sequence of decisions, endurance, and leadership under extreme conditions.",
     "Endurance expedition ship ice 1915;Ernest Shackleton expedition crew;Elephant Island Antarctica"),
    ("The City That Built a Modern Sewer System",
     "A severe outbreak of cholera and the polluted River Thames pushed Victorian London to rethink sanitation. Engineer Joseph Bazalgette led the construction of a vast sewer network that carried waste away from crowded districts. The system was built in stages and required enormous tunnels, pumping stations, and public investment. It became a major example of infrastructure that people rarely notice when it works, even though it protects millions.",
     "Joseph Bazalgette London sewer;Victorian London sewer tunnel;Crossness pumping station"),
    ("The Ancient Library We Cannot Rebuild",
     "The Library of Alexandria became a symbol of ancient scholarship, but its history is more complicated than the popular story of one fire destroying all knowledge. The institution changed over time, and the loss of books likely happened through multiple episodes of political upheaval, neglect, and damage. Scholars gathered texts from across the Mediterranean world, making the library an ambitious center of learning. Its real story is a warning about how fragile knowledge institutions can be.",
     "Ancient Library of Alexandria reconstruction;Alexandria ancient harbor illustration;ancient Greek papyrus scrolls"),
    ("The Sailors Who Navigated Without Compasses",
     "Polynesian navigators crossed vast stretches of the Pacific using detailed knowledge of stars, ocean swells, winds, birds, and cloud patterns. Their voyages connected islands separated by thousands of kilometres, long before satellite navigation or modern instruments. This was not guesswork: knowledge was taught, practiced, and refined across generations. The achievement shows that sophisticated navigation can be built from close observation of the natural world.",
     "Polynesian traditional voyaging canoe;wayfinding star navigation Pacific;Polynesian double hulled canoe"),
    ("The King Whose Pilgrimage Shook Gold Markets",
     "Mansa Musa ruled the Mali Empire in the fourteenth century, when West African gold and trade routes connected the region to North Africa and beyond. During his pilgrimage to Mecca, his large entourage passed through Cairo, where later accounts described substantial gold spending and its effect on local prices. Exact figures are uncertain, but the journey revealed Mali's wealth and international connections to observers far beyond West Africa.",
     "Mansa Musa Catalan Atlas;medieval Mali Empire map;Timbuktu historic trade routes"),
    ("The Scrolls Hidden Near the Dead Sea",
     "Beginning in 1947, ancient manuscripts were discovered in caves near Qumran by the Dead Sea. The Dead Sea Scrolls include biblical texts, community writings, and other works copied over centuries. They gave scholars an unusually rich window into Jewish life and religious thought in the Second Temple period. The scrolls did not answer every historical question, but they showed how varied texts and traditions were in the ancient world.",
     "Dead Sea Scrolls parchment;Qumran caves Dead Sea;Dead Sea Scrolls Hebrew manuscript"),
    ("The Explosion That Flattened a Canadian Harbor",
     "On December 6, 1917, two ships collided in Halifax Harbour, and one carried a large cargo of explosives. The resulting blast devastated nearby communities, killed almost two thousand people, and injured many more. The disaster led to major relief efforts and changes in how dangerous cargo and port emergencies were handled. It remains one of the largest non-nuclear explosions in history and a stark reminder of industrial risk.",
     "Halifax Explosion 1917 archival photograph;Halifax harbour historic ships;Halifax Explosion memorial"),
    ("The Eruption That Sent Ash Around the World",
     "In 1883, the volcanic island of Krakatoa erupted in Indonesia in a series of enormous explosions. The eruption generated tsunamis, devastated nearby coastlines, and sent ash and gases high into the atmosphere. Reports of unusual sunsets appeared far from the eruption zone. The event became one of the best documented major volcanic disasters of its era, showing how a local geological event can have effects across the planet.",
     "Krakatoa 1883 eruption historical illustration;Krakatoa volcanic island;1883 volcanic ash atmosphere"),
    ("The Tunguska Blast That Flattened a Forest",
     "In June 1908, a huge explosion occurred over a remote region near the Tunguska River in Siberia. It flattened trees across a vast area, yet no large impact crater was found. The leading explanation is that an asteroid or comet fragment exploded in the atmosphere before reaching the ground. Scientists continue to study the event because it shows that even an object that breaks apart in the sky can release enormous energy.",
     "Tunguska 1908 flattened forest;Siberian taiga aerial forest;Tunguska expedition archival photo"),
    ("The Roman Road Network That Connected an Empire",
     "Roman roads were built for military movement, administration, trade, and communication. Some routes used carefully prepared foundations and durable surfaces, while bridges and milestones helped travelers cross and understand the network. Not every road was paved with large stone slabs, despite the familiar image. The system helped officials and armies move across a huge territory, and traces of many routes remain visible today.",
     "Roman road Appian Way;Roman road stone paving closeup;Roman milestone inscription"),
    ("The Medieval University That Outlasted Empires",
     "The University of Bologna developed in the late eleventh century and became one of Europe's earliest universities. Students and teachers organized around the study of law, and the institution evolved through changing political systems and centuries of scholarship. Medieval universities were not identical to modern campuses, but they created durable structures for teaching, debate, and recognized qualifications. Their influence can still be seen in how higher education is organized.",
     "University of Bologna historic archway;medieval university manuscript;Bologna old university hall"),
    ("The City That Became a Center of Ancient Paper",
     "The ancient city of Pergamon in Asia Minor became associated with parchment, a writing material made from prepared animal skin. The word 'parchment' is linked to the city's name, although the material was used in other places too. Parchment was durable and could be folded into book-like formats, helping manuscripts survive. The story is a reminder that technologies for storing information often evolve through practical improvements in materials.",
     "Pergamon ancient library ruins;parchment manuscript texture;ancient parchment codex"),
    ("The Fire That Rebuilt Chicago",
     "A major fire swept through Chicago in October 1871, destroying a large part of the city and leaving many people homeless. The causes were more complicated than the famous story about a cow and a lantern, which has never been proven. Rebuilding brought new construction methods, stronger fire regulations, and a wave of architectural experimentation. The disaster became part of the story of how a fast-growing city redesigned itself after catastrophe.",
     "Great Chicago Fire 1871 illustration;Chicago rebuilding 19th century;Chicago Water Tower historic"),
    ("The Greek Fire That Frightened Medieval Fleets",
     "Byzantine sources describe a naval incendiary weapon often called Greek fire, which could burn on water and was especially feared in sea battles. The exact formula has not survived, and historians debate how it was prepared and delivered. It was not a single magical substance that made the Byzantine Empire invincible. Its importance came from secrecy, specialized equipment, and the psychological effect of a weapon that opponents struggled to counter.",
     "Byzantine Greek fire medieval illustration;Byzantine dromon ship reconstruction;medieval naval battle art"),
])

business_stories.extend([
    ("How Toyota Made Small Improvements a Daily Habit",
     "Toyota became known for a production approach that emphasizes reducing waste, improving quality, and giving workers a role in spotting problems. The Toyota Production System developed over decades rather than appearing as one overnight invention. Ideas such as just-in-time production and continuous improvement influenced manufacturers around the world. Its deeper lesson is that efficiency comes from designing a system where problems are visible and people can fix them early.",
     "Toyota production line factory;Toyota lean manufacturing kanban;Japanese auto assembly workers"),
    ("The Sticky Note That Began as a Failed Glue",
     "In 1968, 3M scientist Spencer Silver developed an adhesive that stuck lightly and could be removed without leaving much residue. At first, it seemed to have no obvious use. Years later, colleague Art Fry found a way to use it for bookmarks that stayed in place. The Post-it Note became a major product because an unusual technical discovery met a practical everyday problem. Innovation sometimes depends on connecting ideas across teams.",
     "3M Post-it Notes original;Spencer Silver Art Fry Post-it;sticky notes office desk"),
    ("How IKEA Turned Flat Packs Into a Business Advantage",
     "IKEA built much of its model around furniture customers could transport and assemble themselves. Flat-pack design reduced shipping volume and made large-scale retail more practical, while showroom layouts helped shoppers imagine products in their homes. The approach also shifts some work to the customer, so clear instructions and product design matter. The business lesson is that packaging and logistics can be part of the product strategy, not just a delivery detail.",
     "IKEA flat pack furniture boxes;IKEA showroom interior;flat pack furniture assembly"),
    ("The Fashion Company That Made Speed Its Strategy",
     "Zara became known for responding quickly to changing fashion demand. Its model combines close attention to customer preferences, frequent product updates, and a supply chain designed to move selected items from idea to store relatively quickly. Speed does not mean every product is made locally or instantly; the company uses a mix of sourcing and distribution choices. Its advantage comes from coordinating design, production, and stores as one operating system.",
     "Zara fashion retail store;fashion design studio clothing racks;garment distribution logistics"),
    ("The Delivery Network Built Around One Hub",
     "FedEx helped popularize an overnight delivery model built around a central air hub, where packages are sorted and transferred between flights. A hub-and-spoke network can connect many cities efficiently, but it depends on tight schedules, reliable sorting, and backup plans when weather or equipment disrupts operations. The innovation was not simply faster planes. It was a coordinated network that made a time-sensitive promise possible at scale.",
     "FedEx Memphis air hub night;parcel sorting conveyor belts;FedEx cargo aircraft"),
    ("The Coffee Chain That Sold a Place to Pause",
     "Starbucks grew by offering more than a cup of coffee: its stores were designed as comfortable places between home and work. The company expanded its menu, store formats, and brand experience while building a recognizable routine for customers. That positioning can create loyalty, but it also raises expectations about service, consistency, and atmosphere. A business can compete through the experience surrounding a product as much as through the product itself.",
     "early Starbucks coffee shop Seattle;Starbucks coffee bar interior;coffee barista espresso machine"),
    ("How Adobe Changed From Boxed Software to Subscriptions",
     "Adobe moved its major creative software products toward a subscription model through Creative Cloud, replacing the old pattern of occasional boxed upgrades. The transition gave the company more predictable recurring revenue and let customers receive ongoing updates. It also changed how users paid and raised concerns among customers who preferred permanent licenses. The shift shows that changing a business model can improve revenue stability while creating new customer-trust challenges.",
     "Adobe Creative Suite boxed software;Adobe Creative Cloud apps;graphic designer workstation"),
    ("The Outdoor Brand That Encouraged Repairs",
     "Patagonia built a reputation around durable outdoor clothing and environmental commitments. Its repair and resale initiatives encourage customers to keep products in use longer instead of automatically replacing them. That message can strengthen brand loyalty, but it also challenges the usual retail assumption that more frequent purchases are always better. The business question is whether a company can build long-term trust by aligning its operations with the values it promotes.",
     "Patagonia Worn Wear clothing repair;outdoor jacket repair workshop;Patagonia outdoor apparel store"),
    ("The Tire Company That Created a Travel Guide",
     "Michelin began publishing travel guides to encourage motorists to explore and, indirectly, use more tires. Over time, the guide developed restaurant ratings that became influential in the food world. The company turned a marketing idea into a trusted information product with a life beyond its original purpose. It is an unusual example of a brand building authority by helping customers do something related to its industry.",
     "Michelin Guide red book vintage;Michelin star restaurant kitchen;early automobile road travel"),
    ("The Sports Drink Brand Built on Event Marketing",
     "Red Bull grew by connecting its energy drink with high-energy sports, music, and adventurous events. Rather than relying only on traditional product advertising, the company invested in experiences and media that audiences wanted to watch. That strategy helped make the brand recognizable far beyond the supermarket shelf. The lesson is that content and community can become powerful marketing assets when they reinforce a clear brand identity.",
     "Red Bull Flugtag event;Red Bull air race aircraft;extreme sports event audience"),
    ("The Chip Company That Licensed Its Designs",
     "Arm became influential by licensing processor designs and intellectual property to companies that build their own chips. Instead of manufacturing every processor itself, Arm earns revenue through licensing and royalties as its architecture is used in phones, computers, cars, and other devices. This model allows broad adoption but requires strong technical standards and relationships with partners. It shows how a company can build a business around designs rather than factories.",
     "ARM processor chip closeup;semiconductor wafer fabrication;smartphone system on chip"),
    ("The Payment Network That Does Not Lend You Money",
     "Visa is often mistaken for a bank, but its core role is to operate a payment network that connects consumers, merchants, financial institutions, and processors. Banks typically issue the cards and manage customer credit or deposits, while the network helps authorize and route transactions. The distinction matters because a payment platform can earn value by connecting participants without directly lending to every cardholder.",
     "Visa payment card terminal transaction;global electronic payment network;retail contactless payment"),
    ("The Online Store That Made Selling Easier for Others",
     "Amazon began as an online bookstore and gradually built a marketplace where outside merchants could sell alongside its own retail operation. Third-party sellers expanded product choice, while fulfillment services helped some merchants store and ship goods through Amazon's network. The model creates convenience but also raises questions about fees, competition, and platform power. A marketplace grows when it makes participation valuable for both buyers and sellers.",
     "Amazon early online bookstore website;Amazon fulfillment warehouse;small business ecommerce packing"),
    ("The Company That Made Renting a Room Feel Normal",
     "Airbnb began by helping travelers find short-term stays in homes and spare rooms, offering an alternative to traditional hotels. Its platform connected hosts with guests and built trust through profiles, reviews, payments, and customer support. The model scaled without owning most of the accommodation itself, but it also created local debates about housing, regulation, and neighborhood impact. Platform growth depends on solving trust problems as well as matching supply and demand.",
     "Airbnb early founders apartment;Airbnb host room interior;vacation rental apartment keys"),
    ("The Software Company That Won Developers First",
     "Stripe built payment tools aimed at making it easier for developers and businesses to accept online payments. Clear documentation, APIs, and a relatively simple integration experience helped it spread among internet companies. Payment processing is complicated behind the scenes, involving fraud checks, banking relationships, and local rules. Stripe's story shows how a technical product can win customers by removing friction from a task that businesses need to get right.",
     "Stripe payments developer dashboard;software developer API code laptop;online checkout payment screen"),
    ("The Toy Company That Turned a Brick Into a Platform",
     "LEGO's building system works because pieces made decades apart can still connect in many ways. That compatibility turns individual sets into a larger creative platform: customers can combine parts, rebuild models, and invent their own designs. The company has expanded into games, films, and experiences, but the brick remains central to its identity. A consistent core product can support many new experiences without losing what makes it distinctive.",
     "LEGO interlocking bricks closeup;LEGO creative building workshop;LEGO classic sets collection"),
    ("The Retailer That Built Loyalty Around Low Prices",
     "Aldi built a discount grocery model around a focused product range, private-label goods, efficient stores, and relatively simple operations. Carrying fewer choices can make purchasing and inventory management easier, while customers trade some brand variety for lower prices. The model is not identical in every country, but the principle is consistent: remove costs customers may not value and protect the parts of the experience they do.",
     "Aldi supermarket private label shelves;discount grocery store checkout;Aldi shopping cart store"),
    ("The Company That Made a Shoe Famous With a Slogan",
     "Nike grew from a running-shoe business into a global sports brand through product design, athlete partnerships, and memorable marketing. Its famous slogan, 'Just Do It,' helped connect the brand with motivation and personal achievement rather than only technical footwear features. Advertising cannot replace product quality, but it can give customers a story to associate with a product. Brand meaning can become a competitive asset.",
     "Nike vintage running shoe;Nike Just Do It vintage advertising;athlete running track shoes"),
    ("The Search Engine That Sold Ads Beside Answers",
     "Google's advertising business grew around matching ads to search intent and charging advertisers when people interact with them. This made online advertising more measurable than many traditional formats, while search users could still access organic results. The model depends on relevance, trust, and a large volume of searches. It also creates ongoing questions about privacy, market power, and how clearly paid results should be identified.",
     "early Google search homepage;online search advertising dashboard;digital marketing analytics screen"),
    ("The Airline That Made a Simple Fare Its Strategy",
     "Southwest Airlines helped popularize a low-cost airline model in the United States through choices such as a relatively standardized fleet, quick aircraft turnarounds, and a focus on point-to-point routes. The model helped control costs and keep operations simple, although it has evolved over time and faces changing market conditions. The lesson is that a clear operating strategy can be more powerful than trying to offer every possible service.",
     "Southwest Airlines Boeing 737 aircraft;airline ground crew quick turnaround;Southwest Airlines early advertisement"),
])


# Further reserve inventory: ten more topics per channel for a 15-day runway
# at two scheduled runs per day, assuming one story per channel per run.
history_stories.extend([
    ("The Canal That Changed Global Shipping",
     "The Suez Canal opened in 1869, creating a direct sea route between the Mediterranean and the Red Sea. Ships no longer needed to sail around the southern tip of Africa when travelling between Europe and much of Asia. The canal shortened many journeys and became strategically important for trade and geopolitics. Its history also shows how infrastructure can reshape global commerce far beyond the country where it is built.",
     "Suez Canal 1869 historic opening;Suez Canal ships aerial;19th century canal construction"),
    ("The Great Fire That Reshaped London",
     "A fire began in a bakery on Pudding Lane in September 1666 and spread through much of the City of London. Wooden buildings, narrow streets, and strong winds helped the flames travel. The fire destroyed thousands of homes and many churches, including the old St Paul's Cathedral. Rebuilding changed parts of the city, but the disaster did not instantly create modern fire safety; reforms came gradually.",
     "Great Fire of London 1666 painting;Pudding Lane London historic;Christopher Wren rebuilding London"),
    ("The First Photograph Took Hours to Make",
     "In the 1820s or early 1830s, French inventor Nicéphore Niépce created one of the earliest surviving permanent photographs using a light-sensitive surface. The exposure took many hours, which is why the image is faint and the process was difficult to repeat. Photography later became faster through improvements in chemistry, lenses, and cameras. The first image was not a casual snapshot; it was the result of years of experimentation.",
     "View from the Window at Le Gras photograph;Nicéphore Niépce camera obscura;early photography plate"),
    ("The Ancient Trade Route That Was Never One Road",
     "The Silk Road was not a single paved highway running from China to Europe. It was a shifting network of land and sea routes used by merchants, travellers, diplomats, and religious communities. Goods such as silk, spices, glass, and metals moved along different paths depending on politics, geography, and demand. Ideas and technologies travelled too, making the network important for cultural exchange as well as commerce.",
     "Silk Road ancient trade route map;Silk Road camel caravan illustration;Central Asian historic bazaar"),
    ("The Stone Circle Built Across Many Generations",
     "Stonehenge was not built in one short construction project. Archaeological evidence shows that the monument developed through several phases over many centuries, beginning with earthworks before the large stones were arranged. People transported and positioned massive stones using techniques that researchers continue to study. Its exact purposes changed or remain debated, but the site clearly required planning, shared labour, and repeated rebuilding.",
     "Stonehenge aerial view;Stonehenge sarsen stones closeup;Stonehenge archaeological excavation"),
    ("The Flight That Lasted Only Twelve Seconds",
     "On December 17, 1903, Orville and Wilbur Wright made a powered flight at Kitty Hawk, North Carolina. The first flight lasted about twelve seconds and covered roughly 120 feet. It was not the first human attempt to fly, but it demonstrated controlled, powered, heavier-than-air flight using an aircraft the brothers had designed and tested. Their achievement grew from experiments with gliders, wings, and control systems.",
     "Wright brothers first flight 1903;Wright Flyer aircraft reconstruction;Kitty Hawk Wright brothers monument"),
    ("The Empire That Built Roads Across the Andes",
     "The Inca Empire developed an extensive road network across the Andes, connecting highland settlements, administrative centres, and coastal regions. The routes included stairs, bridges, and paths adapted to steep terrain. Runners and relay stations helped messages move across the empire, while storehouses supported officials and armies. The network shows how infrastructure can hold a state together even where mountains make travel difficult.",
     "Inca road Qhapaq Nan Andes;Inca rope bridge reconstruction;Inca trail stone steps"),
    ("The City That Preserved Its Past in a Cave",
     "The caves near Lascaux in France contain remarkable prehistoric paintings of animals, created roughly 17,000 years ago. The images were made with mineral pigments and placed across walls and ceilings, often in difficult-to-reach spaces. After the cave was opened to the public, changes in humidity and carbon dioxide threatened the paintings, so access was restricted and replicas were created. Preserving art can sometimes mean keeping visitors away from the original.",
     "Lascaux cave paintings horses;Lascaux prehistoric cave art;Lascaux cave replica hall"),
    ("The Manuscript That Helped Save an Ancient Language",
     "The Behistun Inscription in Iran contains a royal proclamation written in Old Persian, Elamite, and Babylonian cuneiform. Because the same message appeared in multiple languages, it helped scholars compare signs and work toward deciphering cuneiform writing. The inscription was carved high on a cliff, making study physically difficult. Like the Rosetta Stone, it shows how multilingual records can become keys to understanding the past.",
     "Behistun Inscription Iran cliff;Behistun cuneiform inscription closeup;ancient Persian relief"),
    ("The Bridge Built Without Modern Steel",
     "The Romans built durable stone bridges across rivers throughout their empire, using arches to distribute weight and foundations designed for local conditions. Some bridges remain in use or survive as major archaeological structures after many centuries. Not every Roman bridge was identical, and repairs and later rebuilding were common. Their legacy is less about one perfect design and more about practical engineering repeated across a huge territory.",
     "Roman stone bridge Alcantara;ancient Roman bridge arch;Roman bridge river engineering"),
])

business_stories.extend([
    ("The Assembly Line That Made Cars More Affordable",
     "Henry Ford did not invent the assembly line, but Ford Motor Company refined moving-line production for automobile manufacturing in the early twentieth century. Breaking complex work into repeatable steps helped reduce the time needed to assemble a Model T. The system also required careful coordination of parts, workers, and machinery. The broader lesson is that productivity often comes from redesigning the whole process rather than asking individuals to work faster.",
     "Ford Model T moving assembly line;historic Ford factory workers;Model T automobile production"),
    ("The Razor Company That Sold a Refill Habit",
     "King C. Gillette helped popularize the safety razor with inexpensive replaceable blades in the early twentieth century. The model made the handle a durable purchase while creating repeat demand for blades. The broader pattern became known as a razor-and-blades strategy, although many businesses use variations of it. It works only when customers see ongoing value and replacement parts remain convenient and trustworthy.",
     "vintage Gillette safety razor;early razor blade advertisement;classic shaving razor blades"),
    ("The Chocolate Company That Turned a Bar Into a Brand",
     "Cadbury grew from a small family business selling drinking chocolate into a major confectionery company. Its expansion involved product development, manufacturing investment, distribution, and distinctive packaging. The company also became associated with the model village of Bournville, built around its factory and employee welfare ideas. The story shows how a consumer brand can be shaped by production choices and the communities around its business.",
     "Cadbury vintage chocolate advertisement;Bournville Cadbury factory historic;classic chocolate bar packaging"),
    ("The Online Retailer That Made Fast Delivery a Membership",
     "Amazon Prime began as a paid membership offering faster shipping, then expanded to include digital services and other benefits. The bundle gives customers a reason to shop more often on one platform, while the company uses membership revenue and customer loyalty to support its wider retail ecosystem. The strategy is powerful but expensive to operate: delivery speed requires warehouses, logistics, and reliable last-mile networks.",
     "Amazon Prime delivery van;Amazon warehouse package conveyor;Amazon Prime membership screen"),
    ("The Phone Brand That Could Not Keep Its Lead",
     "BlackBerry became famous for secure mobile email and physical keyboards, especially among business users. As touchscreen smartphones and app ecosystems changed customer expectations, the company struggled to maintain its position in handsets. BlackBerry later shifted its focus toward software and security services. Its history is not simply about one product being better; it shows how a company's strengths can become less decisive when the market changes around them.",
     "BlackBerry classic keyboard phone;BlackBerry smartphone evolution;early business mobile email device"),
    ("The Pizza Chain That Made Ordering a Process",
     "Domino's expanded through a standardized operating model built around a focused menu, repeatable preparation, and delivery operations. The company later invested heavily in digital ordering and tracking, turning the customer experience into a technology problem as well as a food-service problem. Its growth shows how a service business can compete by making the entire process—from ordering to delivery—more predictable and convenient.",
     "Dominos Pizza delivery store;pizza chain kitchen preparation;online pizza order tracking screen"),
    ("The Retail Club That Makes Membership the Product",
     "Costco's warehouse-club model asks customers to pay an annual membership fee in exchange for access to bulk products and value pricing. Membership revenue helps support the business, while a focused range of products and high sales volume help keep operating costs under control. The model depends on customers believing they save enough to justify renewing. Loyalty is not automatic; it must be earned every year.",
     "Costco warehouse club interior;Costco membership card;bulk shopping warehouse shelves"),
    ("The Computer Company That Changed Its Business Model",
     "IBM began as a business-machine company and became a major force in computing through hardware, software, and services. Over time it shifted emphasis as customer needs changed, including moving away from some commodity hardware markets and investing in enterprise services and software. The company's history is not a straight line of success, but it illustrates how large organizations repeatedly have to decide which capabilities to keep and which businesses to leave.",
     "IBM early tabulating machine;IBM mainframe computer room;IBM historic computing advertisement"),
    ("The Game Console Rivalry That Changed Marketing",
     "The competition between Nintendo and Sega in the late 1980s and early 1990s helped shape the modern video-game console market. Both companies used distinctive characters, hardware features, and bold advertising to attract young players. Their rivalry was not only about technical specifications; it was about identity, exclusive games, and how a brand spoke to its audience. Competition can accelerate innovation when customers have meaningful alternatives.",
     "Nintendo Sega console rivalry;Sega Genesis Mega Drive console;Nintendo Super Nintendo console"),
    ("The Company That Made Shipping Containers Standard",
     "Standardized shipping containers transformed global trade by allowing goods to move between ships, trains, and trucks without being unpacked at every transfer. Entrepreneur Malcolm McLean helped drive containerization in the 1950s, and ports gradually redesigned cranes, terminals, and logistics around the new system. The result was faster handling and lower costs, but it required coordination across shipping companies, ports, and governments.",
     "Malcolm McLean shipping container;container ship port cranes;historic containerization cargo ship"),
])



# Fresh reviewed local story reserve (December 2026). Keep these topics distinct from
# both the durable publication ledger and the legacy blocked-topic list.
history_stories.extend([
    ("The Dome Brunelleschi Built Over Florence",
     "Florence's cathedral needed a dome no builder knew how to support. The enormous opening was too wide for ordinary construction methods, and a forest of wooden scaffolding would have been impractical. Filippo Brunelleschi developed a way to raise the structure using carefully arranged masonry, brickwork, and construction techniques that supported the dome as it grew. The work took decades and became a defining feat of Renaissance engineering. The breakthrough was not a miracle: it was a bold solution to a problem builders had struggled to solve.",
     "Florence Cathedral Brunelleschi dome;Santa Maria del Fiore dome interior;Brunelleschi dome construction"),
    ("Petra's Water System Kept a Desert City Alive",
     "Petra, in present-day Jordan, grew into an important Nabataean city in a dry landscape. Its residents built channels, cisterns, dams, and pipes to collect and manage scarce water from seasonal rain and springs. These systems helped support homes, workshops, and visitors. Petra's famous rock-cut buildings attract attention, but its water engineering was just as important to the city's success.",
     "Petra Jordan ancient water channels;Petra Nabataean cistern;Petra Siq water conduit"),
    ("Angkor's Reservoirs Supported a Vast City",
     "A vast Cambodian city depended on an enormous network of reservoirs. Around Angkor, canals, embankments, ponds, and huge reservoirs called barays stored and moved water across the landscape. This system supported a large urban and agricultural region, but it also required maintenance and coordination. Researchers still debate how climate shifts, infrastructure management, and political change contributed to Angkor's later transformation. The mystery is not simply why the city declined; it is how its water system helped sustain such a remarkable civilization.",
     "Angkor Wat aerial view;Angkor baray reservoir;Angkor ancient canal system"),
    ("The Stone Enclosures of Great Zimbabwe",
     "Great Zimbabwe's enormous stone walls were built without mortar. The settlement flourished in southern Africa between roughly the eleventh and fifteenth centuries, with dry-stone enclosures, passages, and towers forming a major urban center. It was also connected to regional trade networks that moved gold and other goods. This was not an isolated outpost: its architecture reflects skilled builders and a complex local society. Great Zimbabwe challenges old assumptions about where major cities and sophisticated engineering traditions developed.",
     "Great Zimbabwe Great Enclosure stone walls;Great Zimbabwe conical tower;Great Zimbabwe archaeological ruins"),
    ("The Earthen Mounds of Cahokia",
     "North America once had a city of enormous earthen monuments. Near the Mississippi River, Cahokia grew into one of the continent's largest pre-Columbian urban centers. Its neighborhoods, plazas, and many mounds expanded especially during the eleventh and twelfth centuries. Monks Mound remains the largest prehistoric earthwork north of Mexico. The city complicates the idea that large-scale urban life belonged only to Europe, Asia, or Africa. Its remains reveal a sophisticated society whose history is still being studied.",
     "Cahokia Monks Mound aerial;Cahokia mounds Illinois;Cahokia archaeological site plaza"),
    ("The Underground Railway That Changed London",
     "London's first underground trains ran on steam, beneath crowded streets. When the Metropolitan Railway opened in 1863, steam locomotives carried passengers through tunnels and cuttings under the city. The line was designed to connect central districts with major railway terminals and ease street congestion. Smoke and heat made the early underground journey very different from today's Tube, but the experiment worked and later expanded. It helped inspire urban rail systems around the world. The modern metro began with a surprisingly smoky ride.",
     "London Metropolitan Railway 1863;historic London Underground steam train;London Underground vintage station"),
    ("The Lock System That Made the Panama Canal Possible",
     "How can a ship cross Panama without sailing around South America? The Panama Canal solved the problem with locks that lift vessels up to Gatun Lake and lower them toward the opposite ocean. When the canal opened in 1914, it created a much shorter route between the Atlantic and Pacific. Building it demanded massive excavation, disease-control campaigns, and complex engineering. It was not a sea-level ditch; it was a carefully controlled staircase for ships, changing global shipping and geopolitics.",
     "Panama Canal Gatun locks ship;Panama Canal lock gates aerial;Panama Canal historic construction"),
    ("The Railroad That Joined America's Coasts",
     "The First Transcontinental Railroad in the United States was completed in 1869 when the Central Pacific and Union Pacific lines met at Promontory Summit in Utah. The connection made long-distance travel and freight movement across the continent faster than many earlier routes. Construction relied on the labor of thousands of workers, including many Chinese immigrants on the western line. The project reshaped trade, migration, and settlement.",
     "Golden Spike Promontory Summit 1869;Transcontinental Railroad historic train;Central Pacific railroad construction"),
    ("The Discovery of Tutankhamun's Tomb",
     "A sealed doorway in Egypt hid thousands of objects from a royal tomb. In 1922, Howard Carter's team uncovered the entrance to Tutankhamun's tomb in the Valley of the Kings, revealing furniture, jewelry, ritual objects, and other treasures. The tomb had been entered in antiquity, so it was not untouched, but much of its contents survived in remarkable condition. The discovery transformed public interest in ancient Egypt and gave researchers a rare view of royal burial practices.",
     "Tutankhamun tomb discovery Howard Carter;Tutankhamun golden mask;Valley of the Kings tomb KV62"),
    ("The Ship Burial Found at Sutton Hoo",
     "In 1939, excavations at Sutton Hoo in England revealed an Anglo-Saxon ship burial beneath a large mound. The ship's wooden structure had mostly decayed, but its outline remained in the soil, along with remarkable objects including a decorated helmet and metalwork. The burial transformed understanding of early medieval England and its links to wider European networks. It is a reminder that a grave can preserve evidence of trade, power, and craftsmanship.",
     "Sutton Hoo ship burial excavation;Sutton Hoo helmet;Sutton Hoo burial mound"),
    ("The Scrolls That Survived in a Roman Villa",
     "A volcano buried a library, leaving its scrolls too fragile to open. When Vesuvius erupted in AD 79, it buried Herculaneum and preserved the Villa of the Papyri beneath volcanic material. The library's carbonized papyrus scrolls cannot safely be unrolled by ordinary methods, but modern imaging can reveal layers and traces of writing inside them. Researchers are working to recover texts without physically opening the scrolls. An ancient library may still contain works the world has never read.",
     "Herculaneum carbonized papyrus scrolls;Villa of the Papyri Herculaneum;Herculaneum scroll imaging"),
    ("The Palace Complex Beneath Crete's Olive Groves",
     "Crete's famous palace was rebuilt and changed over many centuries. At Knossos, archaeologists uncovered storerooms, courtyards, staircases, and vivid wall paintings linked to Minoan civilization. The complex was not built all at once: the site was adapted through different periods, leaving layers of architecture and use. Those remains offer clues about administration, art, trade, and everyday life in Bronze Age Crete. The real story is a living complex that evolved, not a single palace frozen in time.",
     "Knossos Palace Crete;Knossos Minoan fresco;Knossos archaeological palace courtyard"),
    ("The Roman Aqueduct That Still Stands in Southern France",
     "How did Roman engineers carry water across a deep valley? The Pont du Gard in southern France carried an aqueduct across the Gardon River valley on stacked stone arches. It formed one section of a much longer system that transported water toward Nemausus, now Nîmes. The builders had to maintain a carefully controlled gradient over a long distance, allowing gravity to do the work. The surviving bridge is impressive, but its greatest achievement was being part of a network that made a city function.",
     "Pont du Gard Roman aqueduct;Pont du Gard arches river;Roman aqueduct Nimes"),
    ("The Bridge That Opened Across the Thames",
     "London built a bridge that could split open for passing ships. Tower Bridge, opened in 1894, used two lifting bascules that could rise while pedestrians crossed the high-level walkways between its towers. The design solved a difficult problem: the city needed a new river crossing without blocking access to the busy Pool of London. Its machinery and architecture made the bridge both practical and instantly recognizable. More than a landmark, it remains a working piece of engineering over the Thames.",
     "Tower Bridge London raised bascules;Tower Bridge 1894 historic photograph;Tower Bridge high-level walkway"),
    ("The Doctor Who Helped Turn Vaccination into a Practice",
     "In 1796, English physician Edward Jenner tested the idea that exposure to cowpox could protect against smallpox. His work helped establish the principle of vaccination, although the practice developed through later research and public-health campaigns. Smallpox was eventually eradicated through a coordinated global vaccination effort, certified by the World Health Organization in 1980. The story shows how one medical observation can contribute to a major public-health transformation.",
     "Edward Jenner smallpox vaccination;historic smallpox vaccination illustration;WHO smallpox eradication campaign"),
    ("The First Modern Olympic Games Returned to Athens",
     "The modern Olympics began as a revival, not a simple return. In 1896, athletes from a relatively small group of countries competed in events including athletics, cycling, gymnastics, swimming, and wrestling. The organizers drew inspiration from ancient Greek competition while creating a new international sporting event shaped by nineteenth-century institutions. The first modern Games helped establish a tradition that would grow dramatically. Their beginning was smaller, more experimental, and more modern than the name suggests.",
     "Athens 1896 Olympic Games;Panathenaic Stadium 1896 Olympics;1896 Olympic athletes historic"),
    ("The Walls That Protected Constantinople for Centuries",
     "For centuries, attackers faced Constantinople's layered stone defenses. The Theodosian Walls, built and expanded in the fifth century, combined a ditch, an outer wall, and a massive inner wall reinforced with towers. This system helped protect the Byzantine capital through repeated sieges, though it could not hold forever. Ottoman forces captured the city in 1453. The walls reveal how engineering shaped the survival of a capital—and how even formidable defenses eventually meet new weapons and changing strategies.",
     "Theodosian Walls Istanbul;Constantinople ancient city walls;Theodosian Walls towers"),
    ("The Medieval Clock That Still Keeps Time",
     "A medieval clock in England still works without a clock face. The mechanism at Salisbury Cathedral is generally dated to around 1386 and is among the oldest surviving mechanical clocks. Instead of showing time with modern hands, it originally marked the hours by striking bells. The machine reflects a period when public timekeeping became increasingly important to religious and civic life. Its survival offers a rare glimpse of medieval engineering, when measuring time depended on gears, weights, and careful craftsmanship.",
     "Salisbury Cathedral medieval clock mechanism;Salisbury clock 1386;medieval clockwork gears"),
    ("The Map Projection That Changed Navigation",
     "In 1569, Flemish cartographer Gerardus Mercator published a world map using a projection that became especially useful for maritime navigation. It represents constant compass bearings as straight lines, helping sailors plot courses. The trade-off is that areas near the poles appear greatly enlarged, so the map distorts relative land size. The projection is useful for a particular task, but it is not a neutral picture of the planet.",
     "Gerardus Mercator 1569 world map;Mercator projection historic map;Mercator world map detail"),
    ("The Flight Across the Atlantic That Came Before Lindbergh",
     "In June 1919, British aviators John Alcock and Arthur Brown completed the first nonstop transatlantic flight by airplane, travelling from Newfoundland to Ireland in a modified Vickers Vimy bomber. They faced difficult weather and navigation conditions and landed in a bog. Their achievement came eight years before Charles Lindbergh's famous solo flight, showing that aviation milestones often build on less remembered earlier attempts.",
     "Alcock Brown 1919 transatlantic flight;Vickers Vimy aircraft;first nonstop Atlantic flight 1919"),
])

business_stories.extend([
    ("The Computer Service Amazon Built for Other Companies",
     "Amazon Web Services launched in 2006 with services that let developers rent computing infrastructure instead of buying and maintaining all their own servers. The idea grew from capabilities Amazon had developed to operate its retail business. Cloud computing made it easier for startups and established companies to scale technology on demand, while shifting costs toward usage-based services. AWS became a major business in its own right.",
     "Amazon Web Services early launch 2006;AWS data center servers;cloud computing infrastructure"),
    ("The Portable Music Player That Changed How People Listened",
     "Sony introduced the Walkman in 1979, making it practical for people to carry a small cassette player and listen through headphones while moving around. The device did not invent portable audio, but its design helped turn personal listening into a mainstream habit. It changed how people used music in public spaces and helped establish a new category of consumer electronics.",
     "Sony Walkman TPS L2 1979;vintage Sony Walkman cassette player;1980s portable music headphones"),
    ("The Handheld Game Console That Lasted for Years",
     "Nintendo released the Game Boy in 1989, pairing a relatively simple monochrome screen with portable design and games such as Tetris. Its battery life, durability, and recognizable game library helped it compete despite more technically advanced rivals. The Game Boy showed that a successful product is not always the one with the strongest specifications; convenience and a compelling ecosystem can matter more.",
     "Nintendo Game Boy original 1989;Game Boy Tetris cartridge;classic handheld gaming console"),
    ("The Brand Strategy That Made Mickey Mouse More Than a Character",
     "Disney built a business around stories and characters that could extend beyond films into television, theme parks, merchandise, and licensed products. Mickey Mouse became one of its most recognizable symbols, but the larger strategy depended on controlling quality and keeping the characters recognizable across different experiences. The business lesson is that intellectual property can create value across multiple markets when audiences remain attached to it.",
     "Mickey Mouse vintage merchandise;Disney early animation studio;Disney character licensing products"),
    ("The Grocery Model Built Around Fewer Choices",
     "Aldi built its discount grocery model around a limited selection of products, efficient store layouts, and a high share of private-label goods. Fewer items can simplify purchasing, stocking, and inventory management while helping keep prices competitive. The trade-off is that shoppers may find less variety than in a full-range supermarket. The model shows how reducing complexity can become a competitive advantage.",
     "Aldi supermarket interior;Aldi private label grocery shelves;Aldi checkout store"),
    ("The Retailer That Made Distribution a Competitive Weapon",
     "Walmart invested in distribution centers, information systems, and coordinated trucking to move goods efficiently between suppliers, warehouses, and stores. Its logistics network helped keep shelves stocked while supporting a large national footprint. The system required long-term investment and close supplier coordination. Retail success is not only about the price on a shelf; it also depends on how reliably the product gets there.",
     "Walmart distribution center conveyor;Walmart logistics trucks;retail warehouse inventory system"),
    ("The Music Service That Mixed Free Listening with Subscriptions",
     "Spotify launched in 2008 with a model that combined an advertising-supported free tier and paid subscriptions. The free service helped attract listeners, while premium features such as ad-free playback gave some users a reason to pay. The model also depends on licensing agreements and payments to rights holders. Freemium can grow an audience, but the economics work only when revenue can support the cost of serving it.",
     "Spotify early app interface;Spotify premium subscription screen;music streaming headphones"),
    ("The Marketplace That Made Buyer Feedback Part of Trust",
     "eBay grew by connecting individual buyers and sellers who often had never met. Its feedback and rating systems gave users a way to assess transaction history and build trust in a marketplace with many independent participants. Ratings cannot eliminate fraud or every bad experience, but they help make reputation visible. The platform's value comes partly from the network of participants and the information they leave behind.",
     "eBay vintage website marketplace;online seller feedback rating;auction marketplace laptop"),
    ("The Consumer Goods Company That Helped Popularize Brand Management",
     "Procter & Gamble developed a brand-management approach in which individual products and brands could be managed with distinct strategies, marketing, and performance goals. This helped large consumer-goods portfolios address different customer needs without treating every product as interchangeable. Brand management later became common across many industries. The lesson is that a company can organize around customer-facing brands as well as factories and product categories.",
     "Procter Gamble vintage advertisements;P&G product brands display;consumer goods brand management"),
    ("The Food Storage Business Built on Demonstrations",
     "Tupperware became widely known for selling reusable food-storage containers through home demonstrations and direct selling. The approach let customers see how the products worked and created a social setting for sales. It also built a network of independent sellers rather than relying only on traditional retail shelves. The model illustrates how distribution and customer education can be part of the product experience.",
     "Tupperware vintage home party;Tupperware classic containers;Tupperware direct sales catalog"),
    ("The Marketing Campaign That Put a Chipmaker Inside the PC",
     "Intel's Intel Inside campaign, introduced in the 1990s, helped make a component manufacturer visible to consumers buying personal computers. Instead of marketing only to computer makers, Intel built brand recognition among end users who might compare processors when choosing a PC. The campaign showed how a supplier can create consumer demand for a product that customers never buy separately.",
     "Intel Inside 1990s advertising;Intel Pentium processor chip;vintage Intel Inside computer sticker"),
    ("The Software Company That Sold Business Tools Over the Internet",
     "Salesforce launched in 1999 with customer-relationship-management software delivered over the internet, reducing the need for customers to install and maintain traditional on-premises systems. The subscription model made the service accessible through a browser and helped popularize software as a service. The shift did not remove every IT cost, but it changed how businesses bought, updated, and paid for enterprise software.",
     "Salesforce early CRM interface;Salesforce cloud software logo;1990s enterprise CRM software"),
    ("The Toy Studio That Turned Storyboards into a Production System",
     "Pixar developed a distinctive animation process that combined story development, computer graphics, and repeated review. Story teams use storyboards to test the structure and emotion of a film before expensive final production is complete. The process does not guarantee a hit, but it gives teams a way to discover problems early and revise the story. Creative businesses often depend on disciplined systems as much as inspiration.",
     "Pixar storyboard wall;Pixar animation studio production;Toy Story original storyboard"),
    ("The Retailer That Made Its Own Store Brand a Main Attraction",
     "Trader Joe's built a grocery identity around a curated assortment, many private-label products, and a distinctive store experience. By focusing on a smaller selection than many large supermarkets, it can introduce unusual products and maintain a recognizable personality. Private labels can also give retailers more control over sourcing and pricing. The model depends on customers trusting the retailer to choose products worth trying.",
     "Trader Joes store interior;Trader Joes private label products;Trader Joes grocery shelves"),
    ("The Company That Turned a Search Engine into an Advertising Business",
     "Google developed an advertising model that connected search queries with relevant sponsored listings. Advertisers could bid on keywords and pay when users clicked, making search intent commercially valuable. The model created a large revenue stream around a service people could use without paying directly. Its success also raised lasting questions about advertising, privacy, and the influence of ranking systems.",
     "Google AdWords early interface;Google search advertising sponsored results;early Google search homepage"),
    ("The App Store That Changed How Software Reached Phones",
     "Apple launched the App Store in 2008, giving iPhone users a central place to discover and install third-party applications. Developers gained access to a large customer base and a standardized distribution system, while Apple controlled review, payments, and platform rules. The store helped create a new mobile software economy, but it also gave the platform owner significant power over distribution.",
     "Apple App Store launch 2008;original iPhone app store screen;early iPhone applications"),
    ("The Hybrid Car That Helped Make Electrification Mainstream",
     "Toyota introduced the Prius in Japan in 1997 and later expanded it internationally. Its hybrid system combined a gasoline engine with an electric motor, allowing the car to use energy more efficiently in many driving conditions. The Prius did not make every trip emission-free, but it helped make hybrid technology familiar to mass-market buyers and encouraged other automakers to develop alternatives.",
     "Toyota Prius first generation 1997;first generation Prius hybrid engine;Toyota Prius early advertisement"),
    ("The Coffee Chain That Put Rewards on a Phone",
     "Starbucks expanded its loyalty program through a mobile app that combined payment, rewards, and ordering features. The app made repeat purchases easier while giving the company a direct channel for offers and customer engagement. Digital loyalty can increase convenience and repeat visits, but it also requires careful handling of customer data and a reliable in-store process.",
     "Starbucks mobile order app;Starbucks Rewards early app;Starbucks mobile payment store"),
    ("The Open Software Platform That Helped Android Spread",
     "Google introduced Android as an open-source mobile operating system that device makers could adapt for different phones and markets. This helped a wide range of manufacturers enter the smartphone business without building a complete operating system from scratch. The platform's openness encouraged scale and variety, while also creating challenges around updates, compatibility, and security across many devices.",
     "Android first smartphone 2008;early Android operating system interface;Android phone manufacturers lineup"),
    ("The Company That Made Home Improvement a Warehouse Experience",
     "The Home Depot grew by building large-format stores with broad selections of tools, building materials, and home-improvement products. Its model served both professional contractors and do-it-yourself customers, combining product range with staff advice and in-store availability. The warehouse format required substantial inventory and logistics, but it made a wide range of supplies accessible in one trip.",
     "Home Depot first store historic;Home Depot warehouse store aisles;home improvement tools retail shelves"),
])

# Newly reviewed History Shorts sources (December 2026):
# H4 longitude watch: https://www.rmg.co.uk/collections/objects/rmgc-object-79142
# Magna Carta timeline: https://www.nationalarchives.gov.uk/education/teaching-resources/magna-carta-1214-1225/
# Apollo 13 mission history: https://www.nasa.gov/missions/apollo/apollo-13-mission-details/
# Lewis chessmen: https://www.nms.ac.uk/discover-catalogue/the-story-of-the-lewis-chess-pieces
# Mary Anning fossils: https://www.nhm.ac.uk/discover/mary-anning-fossils.html
# John Snow cholera map: https://wellcomecollection.org/works/uxgfjt62
# Mohenjo-daro: https://whc.unesco.org/en/list/138/
# Ashmolean Museum history: https://www.ashmolean.org/history-ashmolean
# Diamond Sutra: https://idp.bl.uk/discover/learning/dunhuang/collection-items/cave-17-the-library-cave/
# Fayum portraits: https://www.namuseum.gr/en/collection/fayum-portraits/
# London Beer Flood: https://www.londonmuseum.org.uk/collections/v/object-495073/talliss-london-street-views-no-53-tottenham-court-road-division-3/
# Penny Black: https://about.usps.com/who/profile/history/stamps-postcards.htm
# Florence Nightingale's data visualisation: https://academic.oup.com/jrssig/article/17/2/26/7029585
# Great Exhibition: https://www.vam.ac.uk/articles/the-great-exhibition-of-1851

history_stories.extend([
    ("The Watch That Helped Ships Find Their Longitude",
     "How could sailors find longitude when land disappeared? John Harrison spent decades developing clocks that could keep accurate time at sea, where motion and changing temperatures challenged ordinary timepieces. His H4, completed in 1759, was a remarkably precise marine watch and performed well in sea trials. Knowing the time at a reference location helped navigators calculate longitude. Harrison’s solution was ingenious, but recognition and payment from the authorities came slowly. It changed navigation for generations.",
     "John Harrison H4 marine chronometer;H4 longitude watch Royal Museums Greenwich;18th century navigation instruments"),
    ("Magna Carta Was Cancelled Just Weeks After It Was Sealed",
     "A famous charter was cancelled weeks after it was sealed. In June 1215, King John agreed to Magna Carta after pressure from rebellious barons. The charter set limits on royal power and promised certain legal protections, but it did not end the conflict. In August, Pope Innocent III annulled it, and civil war followed. The document survived because later rulers reissued revised versions, giving it a much longer life than its first agreement and preserving its legacy for later generations.",
     "Magna Carta 1215 original parchment;King John Runnymede Magna Carta;National Archives Magna Carta document"),
    ("A Moon Landing Mission Became a Fight to Get Home",
     "A Moon landing mission suddenly became a rescue operation. In April 1970, an oxygen tank failure aboard Apollo 13 damaged the spacecraft and left the crew without normal power and water supplies. The lunar landing was abandoned. The astronauts used the Lunar Module as a temporary lifeboat while mission controllers worked through new procedures to conserve power and other resources. Apollo 13 returned safely, becoming a famous example of engineering under pressure and teamwork under extreme conditions.",
     "Apollo 13 spacecraft mission NASA;Apollo 13 Lunar Module Aquarius;Apollo 13 crew recovery 1970"),
    ("The Medieval Chess Pieces Buried on a Scottish Island",
     "A hidden medieval treasure left one question unanswered. The Lewis hoard, discovered on the Isle of Lewis and exhibited in 1831, contained 93 gaming pieces, including figures from several chess sets. Most were carved from walrus ivory, probably in Norway in the late twelfth or early thirteenth century. Their expressive faces and detailed clothing reveal a world linked by trade across the North Atlantic. The person who buried them remains unknown, as does the reason they were hidden.",
     "Lewis chessmen walrus ivory National Museums Scotland;Uig Isle of Lewis chessmen hoard;medieval Norse chess pieces closeup"),
    ("The Teenager Who Unearthed a Giant Sea Reptile",
     "A strange fossil skull changed one teenager's life. In 1811, Joseph Anning found the skull of an enormous marine reptile near Lyme Regis. His younger sister Mary later uncovered the rest of the skeleton, working carefully through the rock over many months. The specimen became one of the first largely complete ichthyosaurs to be scientifically described. Mary went on to make other major fossil discoveries, despite having little formal education and receiving limited recognition during her lifetime.",
     "Mary Anning ichthyosaur fossil Natural History Museum;Lyme Regis Jurassic Coast fossils;Mary Anning fossil hunter portrait"),
    ("The Map That Helped Track a Cholera Outbreak",
     "One London doctor used a map to challenge a deadly theory. During the 1854 cholera outbreak in Soho, John Snow marked where victims lived and noticed a concentration around a public water pump on Broad Street. He argued that contaminated water, not poisonous air, was spreading the illness. The pump handle was removed after his recommendation, although the outbreak was already declining. His investigation became an influential example of using geography and evidence to understand disease.",
     "John Snow 1854 cholera map Broad Street;Broad Street pump Soho cholera history;John Snow epidemiology map"),
    ("The Ancient City With Drains Beneath Its Streets",
     "This ancient city had street drains thousands of years ago. Mohenjo-daro was built largely with baked bricks, and many homes connected to covered drainage channels running beside carefully planned streets. The city also had public structures, including the famous Great Bath. Archaeologists still debate aspects of its political and social organization, but its urban planning shows that sophisticated sanitation existed long before modern cities. Its remains were brought to wider attention after the site was identified in 1922.",
     "Mohenjo-daro ancient city aerial ruins;Mohenjo-daro drainage brick streets;Mohenjo-daro Great Bath UNESCO"),
    ("The Museum That Opened to the Public in 1683",
     "One of the world's earliest university museums began with a private collection. Elias Ashmole gave his collection to the University of Oxford in 1682, and the Ashmolean Museum opened the following year. It became Britain's first public museum and the world's first university museum. Visitors could encounter objects gathered from many cultures and fields of knowledge, reflecting the curiosity of the seventeenth century. The collection has changed greatly since then, but the idea of a museum open to the public endured.",
     "Ashmolean Museum Oxford original building;Elias Ashmole portrait;Ashmolean Museum historic collections gallery"),
    ("The Printed Scroll Dated to the Year 868",
     "A five-metre-long book scroll carries a date more than a thousand years old. The Diamond Sutra was printed in China using carved wooden blocks, and its closing note records that it was made on 11 May 868. It was discovered in the Library Cave near Dunhuang, alongside thousands of manuscripts and other documents. The scroll is recognized as the earliest dated printed book to survive complete. Its careful printing shows that the technology was already highly developed.",
     "Diamond Sutra 868 British Library scroll;Dunhuang Library Cave manuscripts;Diamond Sutra woodblock printed frontispiece"),
    ("The Painted Faces That Preserved Roman-Egyptian Lives",
     "Ancient painted faces still stare out from Egyptian mummies. Known as Fayum portraits, they were made in Roman Egypt, especially between the first and third centuries AD. The portraits show men, women, and children with individual hairstyles, clothing, and expressions. They were painted on wooden panels and placed over the faces of mummies. The images combine artistic traditions from different cultures living in Egypt under Roman rule, preserving glimpses of people who lived nearly two thousand years ago.",
     "Fayum mummy portraits Roman Egypt;Hawara mummy portraits Petrie Museum;ancient Egyptian painted mummy portrait"),
    ("London's Beer Flood Came From a Broken Brewery Vat",
     "A brewery accident sent beer rushing through a London neighborhood. In October 1814, a huge vat at the Meux and Company brewery ruptured, damaging other containers and sending beer into nearby streets and homes in St Giles. The flood overwhelmed parts of the crowded neighborhood and became one of the strangest industrial disasters in British history. It was not a festival or a prank: the accident exposed the risks of enormous storage vessels operating beside densely populated homes.",
     "London Beer Flood 1814 brewery illustration;Meux Horse Shoe Brewery vat 1814;St Giles London 19th century streets"),
    ("The Stamp That Changed How the World Sent Letters",
     "A tiny black stamp changed who paid to send letters. Britain changed its postal system in 1840 by introducing adhesive stamps that let the sender pay in advance. The Penny Black carried a portrait of the young Queen Victoria and covered a standard one-penny letter. The reform made postage simpler and more predictable, helping mail become more accessible. A small printed label helped transform a service used across an expanding society and became a model for postal systems elsewhere.",
     "Penny Black first postage stamp 1840;Queen Victoria Penny Black stamp closeup;historic British postage letter 1840"),
    ("The Nurse Who Used a Diagram to Challenge Military Deaths",
     "A nurse used a diagram to expose preventable deaths. During and after the Crimean War, Florence Nightingale gathered evidence about deaths in military hospitals and presented it in a circular diagram that made the scale of the problem easier to see. Her analysis showed that disease and poor sanitation accounted for many deaths, not only battlefield wounds. The graphic helped communicate why hospital reform mattered. Nightingale is remembered as a nurse, but she also understood how clear data could influence decision-makers.",
     "Florence Nightingale polar area diagram Crimean War;Florence Nightingale nurse portrait;Nightingale rose diagram original"),
    ("The Glass Palace That Drew Six Million Visitors",
     "A giant glass building turned a London exhibition into a global spectacle. The Great Exhibition opened in Hyde Park in 1851, displaying inventions, manufactured goods, and cultural objects from around the world inside the Crystal Palace. The event ran for five and a half months and welcomed more than six million people. The temporary structure was later dismantled and rebuilt in south London, where it became a popular landmark before a fire destroyed it in 1936.",
     "Crystal Palace Great Exhibition 1851 interior;Joseph Paxton Crystal Palace Hyde Park;Great Exhibition 1851 historic crowd")
])

channel = os.environ.get("CHANNEL_NAME", "history").strip().lower()
if channel not in ("history", "business"):
    raise SystemExit("CHANNEL_NAME must be history or business")
channel_stories = history_stories if channel == "history" else business_stories

def normalize_topic(value):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", str(value or "").lower()).split())


ledger_path = Path("state/published") / (channel + ".json")
ledger = {"legacy_blocked_topics": [], "entries": []}
if ledger_path.is_file():
    try:
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit("Could not read the durable duplicate ledger: " + str(exc))

used_topics = set()
for value in ledger.get("legacy_blocked_topics", []):
    if value:
        used_topics.add(normalize_topic(value))
for entry in ledger.get("entries", []):
    for value in (entry.get("topic"), entry.get("seed_topic")):
        if value:
            used_topics.add(normalize_topic(value))

available_stories = [
    story for story in channel_stories
    if normalize_topic(story[0]) not in used_topics
]

if not available_stories:
    raise SystemExit(
        f"No unused reviewed local stories remain for channel '{channel}'. "
        "Add more reviewed stories before the next run; no AI API fallback is configured."
    )

run_number = os.environ.get("GITHUB_RUN_NUMBER", "").strip()
if run_number.isdigit() and int(run_number) > 0:
    rotation_index = (int(run_number) - 1) % len(available_stories)
    rotation_source = "unused reviewed local story pool"
else:
    rotation_index = 0
    rotation_source = "first unused reviewed local story"
title, video_script, image_searches = available_stories[rotation_index]

with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as env:
    env.write("CHANNEL_NAME=" + channel + "\n")
    env.write("STORY_TOPIC=" + title + "\n")
    env.write("STORY_SEED_TOPIC=" + title + "\n")
    fallback_question = (
        f"What do you think really happened in {title}?"
        if channel == "history" else
        f"Would you have made the same decision in {title}?"
    )
    env.write("CTA_COMMENT_QUESTION=" + fallback_question + "\n")
    env.write("IMAGE_SEARCHES=" + image_searches + "\n")
    if video_script:
        env.write("VIDEO_SCRIPT<<STORY_SCRIPT_EOF\n")
        env.write(video_script + "\n")
        env.write("STORY_SCRIPT_EOF\n")

print("Today's channel: " + channel)
print("Unused reviewed local stories: " + str(len(available_stories)))
print("Rotation source: " + rotation_source)
print("Today's local topic: " + title)

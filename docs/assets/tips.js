// Daily tip: one modal, opening by itself once a day for signed-in users only (visitors use the footer link), on the pages build.py lists (never on lessons or assessments).
// TIPS has one Economics and one Computer Science tip per day from START. Links are chapter pages: [IGCSE, A-Level].
// After the last day the list repeats, so add to it (keep hooks fairly timeless).
(function () {
  const START = [2026, 11, 30]; // year, month (0 = January), day

  // [headline, hook + tip, common mistake, try this, question, [options], right option, why, [ig path, a path]]
  const TIPS = {
    econ: [
      ["Do sales always raise revenue?", "Year-end sales are everywhere. If demand is price elastic, a lower price is likely to raise total revenue.",
        "Saying a price cut always raises revenue.", "State the PED, then link it to revenue.",
        "PED is -0.4 and price falls. Revenue is likely to…", ["Rise", "Fall"], 1, "Demand is inelastic, so quantity rises by proportionally less than price falls.", ["section-2/s2-6", "as/s2-2"]],
      ["What does your New Year plan cost?", "An hour of revision could mean an hour less of sport or sleep. Opportunity cost is the next best alternative given up.",
        "Listing every alternative, or only giving a money cost.", "Name the one next best alternative.",
        "You choose revision over football, your second choice, and TV, your third. The opportunity cost is…", ["Football", "Football and TV"], 0, "Only the next best alternative counts.", ["section-1/s1-3", "as/s1-1"]],
      ["Shift or movement?", "A change in the good's own price moves you along the demand curve. A change in something else, such as income or tastes, may shift it.",
        "Shifting the curve because the price changed.", "Ask: did the good's own price cause this?",
        "Coffee becomes more popular. Its demand curve…", ["Shifts right", "Has a movement along it"], 0, "Tastes are not the good's own price, so the whole curve shifts.", ["section-2/s2-2", "as/s2-1"]],
      ["Turn 'explain' answers into chains", "Mock season is close. Each link in a chain of reasoning could earn credit: cause, then effect, then effect on the thing asked about.",
        "Jumping from cause to conclusion.", "Use 'which means' at least twice.",
        "Which is the stronger explanation?", ["Higher income raises demand.", "Higher income raises spending power, so more may be bought at each price."], 1, "It shows how the cause leads to the effect.", ["section-7/skills", "as/exam-skills"]],
      ["Is falling inflation good news for prices?", "Headlines often say inflation has fallen. That usually means prices are still rising, only more slowly.",
        "Writing that lower inflation means lower prices.", "Say 'prices are rising more slowly'.",
        "Inflation drops from 6% to 2%. Prices are likely to be…", ["Lower than before", "Higher than before"], 1, "A positive inflation rate means the average price level is still rising.", ["section-4/s4-7", "as/s4-6"]],
      ["Who pays a sugar tax?", "An indirect tax raises firms' costs, so supply shifts left. The burden is usually shared between buyers and sellers.",
        "Shifting demand instead of supply.", "Shift supply, then compare the new price with the tax.",
        "Demand is price inelastic. More of the tax is likely to fall on…", ["Consumers", "Producers"], 0, "Consumers respond little to price, so firms can pass on more of the tax.", ["section-2/s2-5", "as/s3-2"]],
      ["Strong currency, cheap holidays?", "A depreciation could make exports cheaper to foreign buyers and imports dearer at home.",
        "Mixing up which price changes for whom.", "Convert one export price before and after.",
        "Your currency depreciates. Imports are likely to become…", ["Cheaper", "More expensive"], 1, "Each unit of your currency buys less foreign currency.", ["section-6/s6-3", "as/s6-4"]],
      ["How do you evaluate?", "Evaluation weighs things up. 'It depends' only helps when you say what it depends on and why that matters.",
        "Listing points for and against with no judgement.", "End with: it depends mainly on… because…",
        "Which is the better judgement?", ["It depends on many factors.", "It may work if demand is elastic, because quantity would then respond more."], 1, "It names the condition and explains it.", ["section-7/skills", "as/exam-skills"]],
      ["Inside the curve", "A point inside a PPC suggests some resources are unemployed or used inefficiently.",
        "Calling a move towards the curve economic growth of capacity.", "Capacity growth shifts the whole curve outwards.",
        "Unemployed workers find jobs. The economy is likely to…", ["Move towards the PPC", "Shift the PPC outwards"], 0, "Existing resources are being used; capacity has not changed.", ["section-1/s1-4", "as/s1-5"]],
      ["Why do interest rates make the news?", "A higher interest rate could reduce borrowing and raise saving, which may slow spending and inflation.",
        "Stopping at 'interest rates rise so inflation falls'.", "Include borrowing, spending and total demand.",
        "Interest rates rise. Spending on homes and cars is likely to…", ["Fall", "Rise"], 0, "Borrowing becomes more expensive.", ["section-4/s4-3", "as/s5-3"]],
      ["Costs someone else pays", "Traffic pollution affects people who are not driving. That external cost may lead a free market to overproduce.",
        "Treating private cost and social cost as the same.", "Social cost = private cost + external cost.",
        "Which is an external cost of a factory?", ["Wages it pays", "Smoke harming neighbours"], 1, "It falls on third parties.", ["section-2/s2-9", "as/s3-1"]],
      ["Two deficits, two meanings", "A current account deficit is about trade and income flows with other countries. A budget deficit is about government spending and tax.",
        "Swapping them in an essay.", "Underline 'current account' or 'budget' in the question.",
        "Imports of goods rise a lot. This directly affects the…", ["Current account", "Government budget"], 0, "Imports are recorded in the current account.", ["section-6/s6-4", "as/s6-3"]],
      ["Why can't supply respond at once?", "Crops take time to grow. Supply is likely to be more price elastic when firms have longer to respond.",
        "Saying supply is inelastic without a reason.", "Give time, spare capacity or stocks as the reason.",
        "A firm has plenty of spare capacity. Its supply is likely to be…", ["More elastic", "Less elastic"], 0, "It can raise output quickly when price rises.", ["section-2/s2-7", "as/s2-3"]],
      ["Richer, or just dearer?", "Nominal GDP can rise because prices rise. Real GDP removes the effect of inflation.",
        "Using nominal GDP to show growth.", "Use real GDP, and real GDP per head for living standards.",
        "Nominal GDP rises 5% and prices rise 5%. Real GDP has…", ["Grown about 5%", "Stayed about the same"], 1, "All of the rise is due to prices.", ["section-4/s4-5", "as/s4-1"]],
      ["Normal or inferior?", "When income rises, demand for a normal good tends to rise. Demand for an inferior good tends to fall.", "Calling an inferior good a poor quality good.", "Link the word to income, not quality.", "Incomes rise and bus journeys fall. Bus travel is likely to be…", ["A normal good", "An inferior good"], 1, "Demand moves in the opposite direction to income.", ["section-2/s2-2", "as/s2-2"]],
      ["Substitutes and complements", "A higher price of one substitute may raise demand for the other. For complements, demand may fall.", "Shifting the curve of the good whose price changed.", "Shift only the other good's curve.", "Game consoles become dearer. Demand for games is likely to…", ["Fall", "Rise"], 0, "They are used together.", ["section-2/s2-2", "as/s2-1"]],
      ["Read the axis before the curve", "A diagram earns more when price, quantity, curves and both equilibriums are labelled.", "Drawing a shift with no new equilibrium marked.", "Mark P1, Q1, P2 and Q2.", "Supply shifts right and demand is unchanged. Price is likely to…", ["Rise", "Fall"], 1, "There is more on offer at each price.", ["section-2/s2-5", "as/s2-4"]],
      ["A minimum price leaves a surplus", "A minimum price set above equilibrium may cause quantity supplied to exceed quantity demanded.", "Drawing it below equilibrium, where it has no effect.", "Put the line above the crossing point.", "A maximum price below equilibrium is likely to cause…", ["A shortage", "A surplus"], 0, "Quantity demanded exceeds quantity supplied.", ["section-2/s2-10", "as/s3-2"]],
      ["Why subsidise something?", "A subsidy lowers costs, so supply shifts right. It may raise consumption of goods with benefits to others.", "Forgetting the cost to the government.", "Weigh the benefit against the opportunity cost.", "A subsidy on solar panels is likely to shift…", ["Demand right", "Supply right"], 1, "It lowers the cost of producing them.", ["section-2/s2-10", "as/s3-2"]],
      ["Specialise, but mind the risk", "Division of labour could raise output per worker. Repetitive work may also lower motivation.", "Giving only the benefits.", "Add one drawback and who it affects.", "Which is a drawback of specialisation?", ["Boredom may reduce quality", "Workers gain skill faster"], 0, "The other is a benefit.", ["section-1/s1-2", "as/s1-3"]],
      ["Money has jobs", "Money works as a medium of exchange, a store of value, a unit of account and a standard of deferred payment.", "Listing functions without an example.", "Give a short example for each.", "Comparing two prices uses money as…", ["A store of value", "A unit of account"], 1, "It measures and compares value.", ["section-3/s3-1", "a-level/s9-4"]],
      ["Fixed or variable?", "Fixed costs do not change with output in the short run. Variable costs do.", "Calling all large costs fixed.", "Ask: does it change if output doubles?", "Factory rent is usually…", ["A fixed cost", "A variable cost"], 0, "It is paid whatever the output.", ["section-3/s3-6", "a-level/s7-5"]],
      ["Bigger can mean cheaper", "Economies of scale may lower average cost as a firm grows.", "Saying total cost falls.", "Write 'average cost' each time.", "Bulk buying mainly lowers…", ["Average cost", "The number of units sold"], 0, "Each unit of input may cost less.", ["section-3/s3-5", "a-level/s7-5"]],
      ["Why do wages differ?", "Wages may reflect demand for labour, supply of suitable workers, bargaining power and government rules.", "Saying harder jobs always pay more.", "Explain with demand and supply of labour.", "Few people have a skill that is in high demand. Its wage is likely to be…", ["Lower", "Higher"], 1, "Supply is small relative to demand.", ["section-3/s3-3", "a-level/s8-3"]],
      ["Saving and income", "People with higher incomes are often able to save a larger share.", "Confusing the amount saved with the proportion.", "Calculate saving divided by income.", "Saving 20 from an income of 200 is a saving ratio of…", ["10%", "20%"], 0, "20 ÷ 200 = 0.10.", ["section-3/s3-2", "as/s4-2"]],
      ["One rival or hundreds?", "More competition may push prices down and quality up. A monopoly may have more power over price.", "Saying monopolies are always bad.", "Mention possible economies of scale too.", "A single firm with high barriers to entry is likely to have…", ["Little price-setting power", "Considerable price-setting power"], 1, "Buyers have few alternatives.", ["section-3/s3-7", "a-level/s7-6"]],
      ["Tax and spend", "Fiscal policy uses taxation and government spending. It may raise or lower total demand.", "Mixing it up with interest rates.", "Interest rates belong to monetary policy.", "Which is fiscal policy?", ["Cutting income tax", "Cutting the interest rate"], 0, "It changes taxation.", ["section-4/s4-2", "as/s5-2"]],
      ["Growing capacity", "Supply-side policies aim to raise productive capacity, for example through training.", "Expecting results at once.", "Say the effect may take years.", "Spending on training is likely to shift the PPC…", ["Inwards", "Outwards"], 1, "More skilled workers can produce more.", ["section-4/s4-4", "as/s5-4"]],
      ["Not everyone without a job counts", "The unemployed are usually those without work who are willing and able to work and looking for it.", "Counting full-time students as unemployed.", "Check they are seeking work.", "Someone retired and not looking for work is…", ["Economically inactive", "Unemployed"], 0, "They are not in the labour force.", ["section-4/s4-6", "as/s4-5"]],
      ["Which kind of unemployment?", "Frictional is between jobs. Structural is a mismatch of skills or location. Cyclical comes from weak demand.", "Naming a type without saying why.", "Tie it to the cause in the question.", "Coal miners lack the skills for new jobs. This is mainly…", ["Cyclical", "Structural"], 1, "Their skills do not match the vacancies.", ["section-4/s4-6", "as/s4-5"]],
      ["Cost-push or demand-pull?", "Rising costs may push prices up. Total demand growing faster than supply may pull them up.", "Calling every price rise demand-pull.", "Find what changed first.", "A jump in oil prices is likely to cause…", ["Cost-push inflation", "Demand-pull inflation"], 0, "Firms' costs rise.", ["section-4/s4-7", "as/s4-6"]],
      ["GDP is not happiness", "Real GDP per head can suggest living standards, but says little about leisure, pollution or how income is shared.", "Using total GDP to compare people's lives.", "Divide by population, then add other measures.", "Which also uses health and education?", ["Real GDP", "HDI"], 1, "The Human Development Index combines them with income.", ["section-5/s5-1", "a-level/s11-3"]],
      ["An ageing population", "More older people may raise spending on health and pensions and shrink the workforce share.", "Only listing problems.", "Add one possible response or benefit.", "A higher dependency ratio is likely to mean each worker supports…", ["More dependants", "Fewer dependants"], 0, "There are more dependants per worker.", ["section-5/s5-3", "a-level/s11-4"]],
      ["Why trade at all?", "A country may gain by specialising where its opportunity cost is lower and trading for the rest.", "Saying it must be best at making the good.", "Compare opportunity costs, not totals.", "Comparative advantage depends on…", ["The largest output", "The lowest opportunity cost"], 1, "It is about what is given up.", ["section-6/s6-1", "as/s6-1"]],
      ["Tariff or quota?", "A tariff is a tax on imports. A quota is a limit on the quantity.", "Saying both raise government revenue equally.", "A tariff raises revenue; a quota may not.", "Which directly limits the amount imported?", ["A quota", "A tariff"], 0, "It sets a maximum.", ["section-6/s6-2", "as/s6-2"]],
      ["Data questions: quote a number", "Answers about a table or chart are stronger with figures and units.", "Writing 'it went up' with no numbers.", "Give the start, end and change.", "A value rises from 50 to 60. The percentage change is…", ["10%", "20%"], 1, "10 ÷ 50 = 0.20.", ["section-7/skills", "as/exam-skills"]],
      ["Define before you argue", "A short, accurate definition at the start could keep your answer on track.", "Defining a term by repeating its words.", "Use different words and add an example.", "Which is the better definition of inflation?", ["A sustained rise in the general price level", "When prices inflate"], 0, "It is precise and does not repeat the term.", ["section-7/skills", "as/exam-skills"]],
      ["Merit goods", "Merit goods such as vaccinations may be under-consumed because people undervalue the benefits.", "Saying a merit good is simply a free good.", "Mention information and benefits to others.", "A merit good is likely to be…", ["Over-consumed", "Under-consumed"], 1, "Their full benefits may not be considered.", ["section-2/s2-9", "as/s1-6"]],
      ["Holiday prices", "Before a holiday, demand for travel may rise while seats are limited, so prices could jump.", "Saying firms raise prices for no reason.", "Use demand and inelastic short-run supply.", "Seats are fixed and demand rises. Price is likely to…", ["Rise", "Stay the same"], 0, "Supply cannot respond quickly.", ["section-2/s2-5", "as/s2-3"]],
      ["Public goods and free riders", "A public good is non-excludable and non-rival, so firms may struggle to charge for it.", "Calling anything the government provides a public good.", "Test both features.", "Which is closer to a public good?", ["A cinema seat", "Street lighting"], 1, "Others cannot easily be kept out, and use does not reduce it.", ["section-2/s2-9", "as/s1-6"]],
      ["Central banks", "A central bank may set interest rates, issue currency and act as lender of last resort.", "Treating it like a high street bank.", "Give a role that ordinary banks do not have.", "Who usually lends to banks in a crisis?", ["The central bank", "A stock exchange"], 0, "It is the lender of last resort.", ["section-3/s3-1", "a-level/s9-4"]],
      ["Plan before you write", "Two minutes planning a long answer could stop you repeating yourself.", "Starting to write and hoping a judgement appears.", "Note two sides and your verdict first.", "Where is it useful to decide your judgement?", ["After you finish", "While planning"], 1, "The answer can then build towards it.", ["section-7/skills", "as/exam-skills"]]
    ],
    cs: [
      ["Trace tables without the muddle", "Give each variable its own column, plus one for output. Write a value only when it changes.",
        "Filling in the loop from memory instead of line by line.", "Point at each line as you trace it.",
        "FOR i ← 1 TO 3 … how many times does the loop body run?", ["2", "3"], 1, "Cambridge pseudocode includes both end values.", ["ch-07", "as/s12-3"]],
      ["A revision plan that may stick", "Starting the year with a plan? Short, spaced sessions are likely to beat one long cram.",
        "Re-reading notes and calling it revision.", "Close the book and write what you remember.",
        "Which is likely to help memory more?", ["Three 20-minute quizzes on different days", "One hour of highlighting"], 0, "Recalling and spacing both help.", ["exam-skills", "as"]],
      ["Binary to hex in one step", "Split the byte into two groups of four bits. Each group becomes one hex digit.",
        "Grouping from the left when bits are missing.", "Pad with zeros on the left first.",
        "1010 1111 in hex is…", ["AF", "FA"], 0, "1010 is A and 1111 is F.", ["ch-01", "as/s1-1"]],
      ["Logic circuits: add the middle columns", "Add a truth table column for each gate before the final output.",
        "Working out the output in your head.", "Label each gate output on the diagram.",
        "A AND (NOT B), with A = 1 and B = 1, gives…", ["1", "0"], 1, "NOT B is 0, and 1 AND 0 is 0.", ["ch-10", "as/s3-2"]],
      ["Which loop?", "Use FOR when the number of repeats is known. WHILE checks before the body; REPEAT checks after it.",
        "Using FOR to wait for valid input.", "Ask whether the body must run at least once.",
        "Which loop always runs its body at least once?", ["WHILE", "REPEAT … UNTIL"], 1, "Its condition is tested at the end.", ["ch-08", "as/s11-2"]],
      ["Why your video arrives in pieces", "In packet switching, data is split into packets that may take different routes and be reassembled.",
        "Saying packets arrive in order.", "Mention packet numbers and reordering.",
        "What helps the receiver put packets back in order?", ["The packet number", "The IP address alone"], 0, "The header carries the sequence number.", ["ch-02", "a-level/s14-2"]],
      ["Valid is not the same as correct", "Validation checks data is reasonable. Verification checks it was copied accurately.",
        "Saying validation makes sure data is true.", "Give a check by name, such as a range check.",
        "Typing a password twice is…", ["Validation", "Verification"], 1, "It checks the two entries match.", ["ch-07", "as/s6-2"]],
      ["Answer the context, not just the term", "If the question is about a school library, your points will usually need to mention it.",
        "Writing a textbook definition and stopping.", "Name something from the scenario in each point.",
        "Brand names such as a particular search engine usually…", ["Earn credit", "Do not earn credit"], 1, "Describe the type of hardware or software instead.", ["exam-skills", "as"]],
      ["Off by one", "Check the first and last index of an array before writing the loop.",
        "Assuming every array starts at 0.", "Read the DECLARE line.",
        "ARRAY[1:10] holds how many elements?", ["10", "9"], 0, "Both 1 and 10 are included.", ["ch-08", "as/s10-2"]],
      ["Choosing a primary key", "A primary key identifies each record uniquely.",
        "Choosing a name, which two people may share.", "Look for, or add, an ID field.",
        "Best primary key for students?", ["Surname", "StudentID"], 1, "IDs are designed to be unique.", ["ch-09", "as/s8-1"]],
      ["Spot the fake login", "Phishing uses a message to trick you. Pharming redirects you to a fake site, even from a correct address.",
        "Describing both as 'a fake email'.", "Say how the victim reaches the fake site.",
        "Malicious code sends your correct web address to a fake site. This is…", ["Phishing", "Pharming"], 1, "The redirect happens without a lure to click.", ["ch-05", "as/s6-1"]],
      ["RAM or ROM?", "RAM is volatile and holds what is in use. ROM keeps its contents without power.",
        "Calling RAM permanent storage.", "Use the words volatile and non-volatile.",
        "The start-up instructions are usually held in…", ["ROM", "RAM"], 0, "They must survive power off.", ["ch-03", "as/s3-1"]],
      ["Compiler or interpreter?", "A compiler translates the whole program first. An interpreter translates and runs it a line at a time.",
        "Saying one is always better.", "Match it to the job: developing or distributing.",
        "While debugging, which may be more convenient?", ["Interpreter", "Compiler"], 0, "It stops where the error occurs.", ["ch-04", "as/s5-2"]],
      ["Smaller files, at what cost?", "Lossless compression can rebuild the original exactly. Lossy compression removes some data for good.",
        "Using lossy for a program file.", "Ask whether every bit must survive.",
        "Best for source code?", ["Lossy", "Lossless"], 1, "Losing data would break the program.", ["ch-01", "as/s1-3"]],
      ["Two's complement: check the sign", "In two's complement the left bit has a negative value, such as -128 in a byte.", "Reading it as +128.", "Write the column values first.", "In 8-bit two's complement, 1111 1111 is…", ["-1", "255"], 0, "-128 + 127 = -1.", ["ch-01", "as/s1-1"]],
      ["KiB or kB?", "A kibibyte is 1024 bytes. A kilobyte is 1000 bytes.", "Dividing by 1000 when the question says KiB.", "Underline the unit first.", "2 KiB is…", ["2000 bytes", "2048 bytes"], 1, "2 × 1024 = 2048.", ["ch-01", "as/s1-1"]],
      ["Serial or parallel?", "Serial sends bits one after another on one wire. Parallel sends several at once over several wires.", "Saying parallel is always better.", "Mention distance and skew.", "Over long distances, which is usually preferred?", ["Serial", "Parallel"], 0, "Parallel bits may arrive out of step.", ["ch-02", "as/s2-1"]],
      ["Parity catches some errors", "A parity bit may detect a single flipped bit. Two flipped bits could go unnoticed.", "Saying parity corrects errors.", "Use 'detect', not 'correct'.", "With even parity, 1011000 needs a parity bit of…", ["0", "1"], 1, "There are three 1s, so one more makes four.", ["ch-02", "as/s6-2"]],
      ["The fetch stage", "The program counter holds the address of the next instruction. It is copied to the MAR.", "Saying the PC holds the instruction.", "PC holds an address; CIR holds the instruction.", "Which register holds the current instruction?", ["CIR", "PC"], 0, "The current instruction register holds it while it is decoded.", ["ch-03", "as/s4-1"]],
      ["Interrupts", "An interrupt signals that something needs the processor's attention.", "Saying the current task is lost.", "Mention saving the state and returning.", "After servicing an interrupt, the processor usually…", ["Restarts the computer", "Resumes the earlier task"], 1, "It restores the saved register values.", ["ch-04", "as/s5-1"]],
      ["URL, web page, website", "A URL gives the protocol, domain and path to a resource.", "Calling the internet and the web the same.", "The web is a service that runs on the internet.", "In https://example.com/a, 'https' is the…", ["Protocol", "Domain"], 0, "It says how the data is transferred.", ["ch-02", "as/s2-1"]],
      ["What does DNS do?", "A domain name server may translate a domain name into an IP address.", "Saying DNS downloads the web page.", "Stop at the IP address; the browser then asks the web server.", "DNS turns a domain name into…", ["A MAC address", "An IP address"], 1, "The browser needs the IP address to reach the server.", ["ch-05", "as/s2-1"]],
      ["Sensors in a system", "A microprocessor may compare sensor readings with a stored value and act on the result.", "Saying the sensor makes the decision.", "Sensor reads, processor decides, actuator acts.", "In an automated greenhouse, which opens the window?", ["An actuator", "A sensor"], 0, "It produces the movement.", ["ch-06", "a-level/s18-1"]],
      ["Counting or totalling?", "A count adds 1 each time. A total adds the value itself.", "Not setting either to zero before the loop.", "Initialise, then update inside the loop.", "Which keeps a total?", ["T ← T + 1", "T ← T + Mark"], 1, "It adds the value, not one.", ["ch-07", "as/s11-2"]],
      ["Test at the edges", "Use normal, boundary and erroneous data. Boundary values sit at the limits.", "Testing only values that should work.", "For a range 1 to 10, try 0, 1, 10 and 11.", "For marks 0 to 100, which is a boundary value?", ["100", "50"], 0, "It sits at the limit of the range.", ["ch-07", "as/s12-3"]],
      ["MOD and DIV", "DIV gives the whole number of times. MOD gives the remainder.", "Swapping them.", "Try it with small numbers first.", "MOD(17, 5) is…", ["3", "2"], 1, "17 = 3 × 5 + 2.", ["ch-08", "as/s11-1"]],
      ["Linear search", "It checks each item in turn until found or the list ends.", "Carrying on after the item is found.", "Use a flag in the loop condition.", "The item is not in a list of 20. How many checks?", ["20", "10"], 0, "Every item must be checked.", ["ch-07", "a-level/s19-1"]],
      ["Bubble sort", "Compare neighbours and swap if out of order, then repeat passes until no swaps.", "Swapping without a temporary variable.", "Store one value first.", "After one ascending pass, which is in place?", ["The smallest", "The largest"], 1, "It moves to the end.", ["ch-07", "a-level/s19-1"]],
      ["Procedure or function?", "A function returns a value. A procedure carries out a task.", "Writing a function with no RETURN.", "Check how it is called.", "Which can be used inside an expression?", ["A function", "A procedure"], 0, "It gives back a value.", ["ch-08", "as/s11-3"]],
      ["Comment and name well", "Meaningful identifiers can make code easier to check and change.", "Using x, y and z for everything.", "Name what the value holds.", "Which is the better identifier?", ["n2", "TotalScore"], 1, "It says what it stores.", ["ch-08", "as/s12-2"]],
      ["SELECT, FROM, WHERE", "SELECT picks fields, FROM names the table and WHERE filters records.", "Forgetting quotes around text values.", "Check each clause against the question.", "Which clause filters records?", ["WHERE", "SELECT"], 0, "It sets the condition.", ["ch-09", "as/s8-3"]],
      ["NAND and NOR", "NAND is the opposite of AND. NOR is the opposite of OR.", "Reading the small circle as decoration.", "The circle means invert.", "1 NAND 1 gives…", ["1", "0"], 1, "1 AND 1 is 1, then inverted.", ["ch-10", "as/s3-2"]],
      ["Rows in a truth table", "With n inputs there are 2 to the power n rows.", "Missing a combination.", "Count up in binary.", "How many rows for 3 inputs?", ["8", "6"], 0, "2 × 2 × 2 = 8.", ["ch-10", "as/s3-2"]],
      ["Firewall basics", "A firewall checks traffic against rules and may block it.", "Saying it removes viruses.", "That is the job of anti-malware.", "A firewall mainly…", ["Scans files for viruses", "Filters network traffic"], 1, "It controls what passes in and out.", ["ch-05", "as/s6-1"]],
      ["Encryption hides meaning", "Encrypted data may still be intercepted, but is hard to read without the key.", "Saying it stops hacking.", "Say what it protects: the meaning.", "Encryption turns plaintext into…", ["Ciphertext", "Source code"], 0, "Ciphertext is the unreadable form.", ["ch-02", "a-level/s17-1"]],
      ["High level or low level?", "High level code is easier to read and move between machines. Low level gives closer control of hardware.", "Saying low level is just older.", "Give a use for each.", "A device driver needing direct hardware control may use…", ["A high level language", "Assembly language"], 1, "It works close to the hardware.", ["ch-04", "as/s4-2"]],
      ["Solid state or magnetic?", "Solid state storage has no moving parts and is often faster. Magnetic often costs less per gigabyte.", "Saying one is better without a use.", "Match to the device in the question.", "For a laptop often carried around, which may suit?", ["Solid state", "Magnetic"], 0, "No moving parts makes damage less likely.", ["ch-03", "as/s3-1"]],
      ["Sound sampling", "A higher sample rate or resolution can improve accuracy and makes a larger file.", "Forgetting the file size trade-off.", "State both the gain and the cost.", "Doubling only the sample rate makes the file about…", ["The same size", "Twice the size"], 1, "There are twice as many samples.", ["ch-01", "as/s1-2"]],
      ["Image file size", "An estimate is width × height × colour depth, in bits.", "Forgetting to divide by 8 for bytes.", "Write the units on each line.", "A 10 × 10 image with 8-bit colour needs about…", ["100 bytes", "800 bytes"], 0, "800 bits ÷ 8 = 100 bytes.", ["ch-01", "as/s1-2"]],
      ["Decompose the problem", "Breaking a task into smaller parts could make it easier to write and test.", "Writing one long block of code.", "List inputs, processes, outputs and storage.", "A structure diagram shows…", ["The order of each line of code", "How a system splits into parts"], 1, "It breaks the system into sub-systems.", ["ch-07", "as/s9-1"]],
      ["Read the whole question", "Long programming questions often list several requirements. Each may earn credit.", "Solving the first part and stopping.", "Tick each requirement as you write it.", "Where could you check your code covers everything?", ["Against the bullet list in the question", "Against your memory"], 0, "The list shows what is needed.", ["exam-skills", "as"]],
      ["Cache memory", "Cache is small, fast memory close to the processor that holds frequently used data.", "Saying it is on the hard disk.", "Mention it is quicker to reach than RAM.", "More cache may improve speed because…", ["It stores files for longer", "Fewer slow trips to RAM are needed"], 1, "Data is found closer to the processor.", ["ch-03", "as/s4-1"]]
    ]
  };

  const KEY = "site.tip", COURSE = { "ig-econ": "IGCSE Economics", "a-econ": "A-Level Economics", "ig-cs": "IGCSE Computer Science", "a-cs": "A-Level Computer Science" };
  const root = new URL("../", document.currentScript.src).href;
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const now = new Date();
  const day = Math.round((Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) - Date.UTC(...START)) / 864e5);
  const stamp = `${now.getFullYear()}-${now.getMonth() + 1}-${now.getDate()}`;
  let dlg, email = null;

  // A signed-in answer counts once a day towards points and quests (rewards.js). Kept on this device too, per account.
  function record() {
    if (!email) return;
    const d = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
    try {
      const k = `site.tip.days:${email}`, days = JSON.parse(localStorage.getItem(k) || "[]");
      if (!days.includes(d)) localStorage.setItem(k, JSON.stringify([...days, d]));
    } catch (e) {}
    window.Site.sb?.from("tip_answers").upsert({ email, day: d }, { onConflict: "email,day", ignoreDuplicates: true }).then(() => {});
    document.dispatchEvent(new CustomEvent("tip-answered", { detail: d }));
  }

  const PREF = "site.tip.course", ALL = Object.keys(COURSE);
  const get = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const put = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };

  // The account's own subjects (or the ones it has asked for); visitors and new accounts have none yet.
  async function account() {
    let me = null;
    try { me = await Promise.race([window.Site.whoami(), new Promise((r) => setTimeout(r, 10000))]); } catch (e) {}
    email = (me && me.email) || null;
    const own = (me && me.subjects) || [], asked = (me && me.requested) || [];
    return { signedIn: !!me, mine: (own.length ? own : asked).filter((c) => COURSE[c]) };
  }

  // Only ever one of the account's subjects. The page you are on wins, then your last choice. null means "ask".
  function pickCourse(mine) {
    const here = (location.pathname.match(/\/(ig-econ|ig-cs|a-econ|a-cs)\//) || [])[1], saved = get(PREF);
    const allowed = mine.length ? mine : ALL;
    if (allowed.includes(here)) return here;
    if (allowed.includes(saved)) return saved;
    return mine.length ? mine[((day % mine.length) + mine.length) % mine.length] : null;
  }

  function show(label, accent, html) {
    const date = now.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "long" });
    dlg?.remove();
    dlg = document.createElement("dialog");
    dlg.className = "tip-pop";
    if (accent) dlg.dataset.accent = accent;
    dlg.setAttribute("aria-label", label);
    dlg.innerHTML = `<div class="tip-head"><span>Daily tip · ${esc(date)}</span><button type="button" class="tip-x" aria-label="Close">✕</button></div><div class="tip-body">${html}</div><div class="tip-foot"><button type="button" class="tip-done">Close</button></div>`;
    dlg.addEventListener("click", (e) => { if (e.target === dlg || e.target.closest(".tip-x, .tip-done")) dlg.close(); });
    document.body.appendChild(dlg);
    dlg.showModal();
  }

  function ask(mine) {
    show("Choose your subject", "", `<h2>What do you study or teach?</h2><p>Your tips will match it.</p>
      <div class="tip-opts">${ALL.map((c) => `<button type="button" data-course="${c}">${COURSE[c]}</button>`).join("")}</div>`);
    dlg.querySelectorAll("[data-course]").forEach((b) => b.addEventListener("click", () => {
      put(PREF, b.dataset.course);
      build(b.dataset.course, mine);
    }));
  }

  function build(course, mine) {
    const list = TIPS[course.endsWith("cs") ? "cs" : "econ"];
    const [title, tip, mistake, fix, q, opts, right, why, paths] = list[((day % list.length) + list.length) % list.length];
    const choices = mine.length ? mine : ALL;
    const subject = choices.length > 1
      ? `<select class="tip-subject" aria-label="Subject for tips">${choices.map((c) => `<option value="${c}"${c === course ? " selected" : ""}>${COURSE[c]}</option>`).join("")}</select>`
      : COURSE[course];
    show(title, { "ig-econ": "amber", "a-econ": "plum", "ig-cs": "teal", "a-cs": "indigo" }[course],
      `<p class="tip-kicker">${subject} · 40 seconds</p><h2>${esc(title)}</h2><p>${esc(tip)}</p>
      <div class="tip-pair"><p class="tip-box tip-bad"><b>✕ Common mistake</b>${esc(mistake)}</p><p class="tip-box tip-good"><b>✓ Try this</b>${esc(fix)}</p></div>
      <p class="tip-q"><span>Quick check</span>${esc(q)}</p><div class="tip-opts">${opts.map((o, i) => `<button type="button" data-i="${i}">${esc(o)}</button>`).join("")}</div>
      <p class="tip-why" aria-live="polite"></p>
      <a class="tip-link" href="${root}${course}/${paths[course.startsWith("ig") ? 0 : 1]}/">Open the lessons for this topic →</a>`);
    dlg.querySelector(".tip-subject")?.addEventListener("change", (e) => {
      put(PREF, e.target.value);
      build(e.target.value, mine);
      dlg.querySelector(".tip-subject").focus();
    });
    dlg.querySelectorAll("[data-i]").forEach((b) => b.addEventListener("click", () => {
      dlg.querySelectorAll("[data-i]").forEach((x) => x.removeAttribute("aria-pressed"));
      b.setAttribute("aria-pressed", "true");
      record();
      dlg.querySelector(".tip-why").textContent = (Number(b.dataset.i) === right ? "Yes. " : "Not quite. ") + why;
    }));
  }

  // Opens by itself once a day, and only for a signed-in account.
  async function open(auto) {
    const { signedIn, mine } = await account();
    const mark = `${stamp}|in`;
    if (auto && (!signedIn || get(KEY) === mark)) return;
    // Never on top of another popup; try again on the next page instead.
    if (auto && document.querySelector("dialog[open]")) return;
    const course = pickCourse(mine);
    if (course) build(course, mine); else ask(mine);
    if (signedIn) put(KEY, mark);
  }

  const foot = document.querySelector("footer.site p");
  if (foot) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "tip-open";
    b.textContent = "Daily tip";
    b.addEventListener("click", () => open(false));
    foot.append(" · ", b);
  }

  // Email sign-up and password links are left alone. Other #s (dashboard tabs) still get the tip.
  if (!location.hash.includes("type=")) setTimeout(() => open(true), 800);
  // Signing in does not always load a new page (the admin stays on Profile), so watch for it too.
  // The delay lets the page move on first, and Supabase must not be called from inside this callback.
  window.Site?.sb?.auth.onAuthStateChange?.((event) => { if (event === "SIGNED_IN") setTimeout(() => open(true), 1500); });
})();

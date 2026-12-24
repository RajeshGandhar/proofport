# Interview notes (simple Hinglish)

## Yeh project kya hai, ek minute mein

Banks ka purana COBOL code nayi language mein badalna aasan ho gaya hai. Mushkil sawaal yeh hai: kaise
pata chale ki naya code bilkul purane jaisa chalta hai? Maine AWS CardDemo ke paanch judey hue batch
programs TypeScript mein likhe. Phir same files dono ko di aur har output byte by byte compare kiya.

Yahan tak kaam doosre log bhi kar chuke hain. Meri nayi baat yeh hai: maine naye code mein jaan-boojhkar
tees galtiyan daali, aur dekha ki kaunsa saboot kaunsi galti pakadta hai. Isse pata chalta hai ki "outputs
match ho gaye" ki asli value kitni hai.

## Kaise kaam karta hai

1. `reader/` COBOL padhta hai: record ka layout, files, paragraphs, aur har branch.
2. Har branch par ek chhota probe lagta hai, sirf test wali copy mein. Isse coverage pata chalti hai.
3. `harness/generate.py` input banata hai: limit se ek paisa upar, overflow, ajeeb sign byte, khaali file,
   29 February.
4. Dono systems chalte hain. Return code, log aur har file compare hoti hai.
5. Phir 30 raat ka chain: aaj ka output kal ka input hai, to chhoti galti jama hokar dikhti hai.
6. Aakhir mein tees galtiyan, ek-ek karke, chaaron tarah ke saboot ke saamne.

## Paanch sabse mushkil decisions

1. **Purane bugs ko rakhna ya theek karna?** Rakhe. Example: interest program aakhri account ko kabhi
   update nahi karta. Agar main chupke se theek kar doon to balance badal jaayega aur comparison ka matlab
   khatam. Har bug code mein comment ke saath hai aur `findings/` mein list hai. Decision business ka hai.
2. **Garbage amount par kya karein?** GnuCOBOL garbage digits se bhi hisaab kar leta hai, mainframe
   normally ruk jaata hai. Agar main GnuCOBOL ki nakal karta to emulator se match hota, bank ke system se
   nahi. Isliye naya program saaf mana karta hai, aur harness khud check karta hai ki bytes sach mein kharab the.
3. **Docker nahi tha.** Machine par Docker, WSL aur admin rights nahi the. Maine GnuCOBOL ke packages SHA-256
   se pin karke folder ke andar unpack kiye. Dockerfile diya hai, par chalaya nahi, aur yeh saaf likha hai.
4. **Ek process mein bahut saare cases.** Har case ke liye naya process bahut slow tha. Ek hi process mein
   chalane par purane case ka data file record mein reh gaya aur result galat aaya. Fix: har case ke baad
   program unload. Saboot: sample cases alag process mein bhi chalaye aur result same aaya.
5. **Amount ka type.** `number` se paisa galat ho sakta hai. Isliye `bigint` mein paise, aur overflow
   ka rule ek hi function `fitDigits` mein. Interest cut hota hai, round nahi.

## Dus sawaal jo interviewer poochhega

1. **Kya yeh mainframe ke barabar hone ka proof hai?** Nahi. Yeh GnuCOBOL 3.2 ke barabar hai. EBCDIC sorting,
   invalid digits, compiler options alag ho sakte hain. Asli project mein yahi suite z/OS par chalana agla step hai.
2. **Branch coverage 100% kyun nahi?** Jo branches bachi hain un tak koi input pahunch hi nahi sakta. Har ek ki
   line aur reason `EVIDENCE.md` mein hai.
3. **Coverage poori hai to itne saare random cases kyun?** Coverage batati hai ki line chali, yeh nahi ki sahi
   value par chali. `EVIDENCE.md` ki table mein dekho kaunsi galti kisne pakdi.
4. **30 raat ka chain kyun?** Ek program akela sahi ho sakta hai aur jod galat. Mere hi code mein aisa
   bug tha: ek program ne nayi record jodi, agle ne use key order mein nahi padha. Single-program tests ne nahi
   pakda, chain ne pehli raat mein pakda.
5. **Allowed differences ka matlab cheating to nahi?** Paanch hain, har ek ka number aur apna test hai.
   Comparison sirf do ko jaane deta hai, aur woh bhi sirf sign ke ek byte par.
6. **Packed decimal kya hai?** Ek byte mein do digits, aakhri aadhe byte mein sign: C plus, D minus.
   Zoned mein ek byte mein ek digit, aur aakhri byte mein digit aur sign saath, jaise `G` matlab plus 7.
7. **Planted galtiyan tumne khud chuni, to biased nahi?** Thodi si, haan. List chalane se pehle likhi
   aur baad mein badli nahi. Koi doosra banda apni galtiyan `harness/mistakes.py` mein daal sakta hai.
8. **Yeh line-by-line COBOL kyun nahi lagta?** Records data hain, jobs chhote functions hain, error handling ek
   jagah hai. Script check karti hai: 60 line se lamba function nahi, global state nahi.
9. **AI ne kitna likha?** Code Claude Code ne likha. Bharosa code par nahi, checks par hai: har number
   `verify.py` se aata hai aur koi bhi dobara chala sakta hai. Kisi insaan ne abhi poora review nahi kiya.
10. **Agar scale karna ho?** Naya code file ko memory mein padhta hai. Badi file ke liye `FileStore` ka database
    version likhna hoga; jobs nahi badlenge. Yeh maine measure nahi kiya.

## Demo mein live badalne ki teen cheezein

1. **Rounding galti:** `py tools/demo.py --mistake 11`. Ek paise ka farak byte ke saath dikhega. Phir
   `modern/src/lib/money.ts` mein `monthlyInterest` dikhao.
2. **Limit ka boundary:** `modern/src/jobs/postTransactions.ts` mein `creditLimit >= cycleTotal` ko `>` karo,
   phir `modern/` mein `npm test`. "Up to the limit" wala test fail hoga. Wapas theek karo.
3. **Purana bug theek karo:** `modern/src/jobs/calculateInterest.ts` mein loop ke baad aakhri account ko settle
   karo aur `py tools/demo.py` chalao. Sirf aakhri account ka balance alag dikhega. Yahi woh jagah hai jahan business
   ko decide karna hota hai.

# Ascendant marketing plan, v3 (8 Dec 2026)

Status: revised with Gary's answers of 8 Dec 2026 (second round: discount mechanism, countries, referral, site changes). Remaining **[GUESS]** items are marked. Nothing here has been sent or posted anywhere.

## 1. Facts this plan rests on

- The site is **live now**, so there is no launch date to wait for. Selling can start immediately.
- ascendant.academy: about 619 interactive lessons across Cambridge IGCSE and A-Level **Economics (0455, 9708)** and **Computer Science (0478, 9618)**, built by a practising teacher.
- List prices, USD per year: Basic $100 per subject, Full $200, All-Access $300, Teacher $500, School $50 per student per subject (30-day evaluation, minimum 25 students).
- **Discounts (Gary's decision):** 50% off in the rest of 2026, 25% off in 2027 until the exams are over, then full price from the 2027-28 academic year. **Mechanism:** Paddle applies it automatically at checkout, the same way the existing Teacher monthly first-month-half-price discount works, and Gary wants it for All-Access too. The site now has a sale switch (`SALE` in `site_data.py`): a banner and the checkout discount appear only for plans that have a Paddle discount id (`dsc_...`), so nothing is advertised that Paddle will not apply. The ids still have to be created in Paddle and added (see section 7). The 2027 end date (30 June 2027) is an assumption until exam dates are confirmed. School plans are invoiced, so they are quoted by hand.
- **Traffic baseline:** no waitlist yet, and Cloudflare has not been checked. Most current traffic is probably Gary's own students, who have free access. So real "outside" demand is close to zero today and the first job is building an audience.
- **Budget:** minimal. Free marketing first, no paid ads for now. Gary's time is limited and varies week to week, so every task below is sized small and can be skipped without breaking the plan.
- **Brand face:** Gary stays behind the brand publicly for now and is happy to use his name in private messages and direct contact. Public face-to-camera comes later.
- **Markets:** countries with many international schools, especially ones teaching Cambridge. **[GUESS]** priority list to confirm: China, South Korea, Vietnam, Cambodia, Thailand, Malaysia, Singapore, Hong Kong, UAE, Qatar and other Gulf states, India, Pakistan, Sri Lanka, Kenya, Nigeria, Zimbabwe, Egypt, the UK for independent schools, and any other country with international schools. Confirmed by Gary (China, Korea, Vietnam, Cambodia added). Prices are USD, which suits these markets.

## 2. Goals to 30 June 2027

Because the discount ends after exams and traffic starts from near zero, goals are modest. All numbers are **[GUESS]** until the Cloudflare baseline is known.

| Goal | Target |
|---|---|
| Email list (waitlist plus free sign-ups from outside Gary's classes) | 500 |
| Paid student/parent plans | 60 |
| Teacher plans | 10 |
| School evaluations started | 3, with 1 converting |

Rough revenue check at the 25% discount: 60 students at about $130 is about $8k, 10 teachers at about $375 is about $3.8k, plus one small school. Roughly $12k to $15k. Revenue in 2027-28 at full price is the larger prize, which is why teacher and school relationships built now matter most.

## 3. Strategy in one paragraph

With no budget, win on three free things: **(1) teachers**, who bring whole classes and want a pilot, **(2) search and content** built from the free sample lessons, and **(3) Gary's existing network and students' families**. The discount (50% now, 25% in 2027) is the urgency lever for students and parents; a free 30-day class pilot is the lever for teachers and schools.

## 4. Track A: Teachers and schools (starts now)

Teachers and heads of department plan next year's resources from about March to June, so December to May is the time to be tried and recommended.

**Message:** "Interactive lessons for the whole Cambridge syllabus, made by a teacher who teaches it. Try a lesson free, then run a free 30-day pilot with your class."

**Channels (all free)**
1. **Private outreach by Gary** to teachers he knows: colleagues, former schools, other Cambridge teachers he has met. Personal email or message, no mass mailing. Start with 20 people.
2. **International-school lists:** build a spreadsheet of Cambridge schools in the priority countries from Cambridge's school locator and school websites; find the head of Economics or Computer Science. Send 5 to 10 individual emails a week, personalised, each linking one relevant free lesson. Follow up once after 10 days.
3. **Teacher communities,** read the rules first: Cambridge teacher groups on Facebook and LinkedIn, the Cambridge teacher forum, and relevant Reddit communities. Give value (a free lesson, a worked exam answer) and answer questions. Gary can do this under the brand name without his face.
4. **Tutors and small centres:** the Teacher plan suits them; reach out via the same lists.
5. **Pilot kit:** one-page "how to run a 30-day pilot" and a short demo video of a lesson (screen recording with voiceover, no face needed).
6. **Testimonials:** from Gary's own class, with his students' and parents' consent, and from the first outside pilot teachers.

## 5. Track B: Students and parents (builds now, peaks Feb to May)

**Message:** "Revise the whole syllabus the way the exam asks for it. Try a free lesson now. 25% off until your exams are over." (50% off until the end of December.)

**Channels (all free)**
1. **Search content (the main engine).** Pages and short posts built around the free sample lessons and exam codes: "IGCSE Economics 0455 revision", "A-Level Economics 9708 notes", "0478 pseudocode", "9618 past paper help", plus topic searches. Aim for 2 pages a month, each linking to the matching free lesson and the pricing page.
2. **Own the email list.** Since there is no waitlist yet: make sure the sign-up/waitlist prompt is visible on every free lesson, and add a plain-language line about the discount. A list is the one asset that builds regardless of platform changes.
3. **Gary's current students and their families:** the easiest first sales and referrals. Ask students to tell friends at other schools; **referral thank-you (approved by Gary):** one month free for the referrer, **[GUESS]** also for the friend who joins. Handled by hand at first: they email support with their friend's name, Gary adds a month (or a Paddle credit). Add a line about it on the pricing page once the process is settled.
4. **Short-form video without a face:** voiceover and screen recordings of diagram builds, trace tables and exam answers on YouTube Shorts, TikTok and Instagram. **[GUESS]** 1 per week, batch-recorded.
5. **Reddit and student forums** (r/igcse, r/alevel, Discord and Telegram study groups): answer questions helpfully, link a free lesson only when it directly answers the question. No spam.
6. **Parents:** international-school parent groups on Facebook and WhatsApp, via teachers and families Gary knows, not cold posting.
7. **Deadline urgency:** two honest messages around the end of the 50% offer (December) and the exam season, without fake countdowns.

## 6. Timeline

| When | Track A (teachers/schools) | Track B (students/parents) |
|---|---|---|
| **Dec 2026 (now)** | Contact list of 20 known teachers; draft outreach email; record 1 demo video; check /schools/ copy | Baseline Cloudflare numbers; add list sign-up prompt to free lessons; announce 50% offer to current students' families; plan first 2 SEO pages |
| **Jan 2027** | Private messages to the 20; start the school spreadsheet; first 5 to 10 emails a week; join 3 teacher groups | 25% offer messaging live; first SEO pages; first 4 short videos; first email to the list |
| **Feb 2027** | Follow-ups; offer pilots; ask pilot teachers for feedback | Revision push: posts by topic; Reddit answers; referral ask to students |
| **Mar to Apr 2027** | Pilot check-ins; convert first school or teachers; draft case study | Peak: weekly video, exam-technique tips, last-minute revision lists |
| **May to Jun 2027** | Thank-yous; collect quotes; renewals groundwork | Exam-week support; end of 25% offer after the exams |
| **Jul to Aug 2027** | Main selling window for 2027-28 at full price, using case studies and quotes | Low season: add content, review what worked; set 2027-28 pricing messaging |

## 7. First actions (next 2 weeks)

**Done in this update (site changes pushed):**
- Sale switch built, off until a Paddle discount id is entered (banner on home and pricing, discount applied at checkout).
- "Launch news" box (home and pricing) reworded to "news and offers", since the site is live.
- Free sample lessons now show "See plans" plus a "Free account" button to signed-out visitors.

**Needs Gary:**
1. In Paddle, create two discounts: 50% (to 31 Dec 2026) and 25% (to 30 Jun 2027), covering the All-Access prices first and then Basic, Full and Teacher. Send me the `dsc_...` ids (they are public, safe to share) and I will switch the banner on, or fill them into `SALE` in `site_data.py` yourself and run build.py.
2. Check Cloudflare Web Analytics and Supabase sign-ups: how many are outside your classes, and which pages bring visitors. This is the baseline.
3. Pick 20 teachers from your network; I draft a short personal email for you to send.
4. Start the school spreadsheet: 30 schools in the top 3 countries.
5. Record one voiceover demo of a free lesson.
6. Write the first SEO page from the Market Equilibrium or Programming Concepts lesson.

## 8. How we will measure

Weekly, 15 minutes: visitors by country, sample-lesson views, sign-ups, list size, trials, paid conversions. Use UTM links on every outside link so Cloudflare shows which channel works. Monthly: keep what produces sign-ups, drop what does not.

## 9. Risks

- **Time:** Gary's time varies, so every task is small and optional; the minimum viable week is 5 personal emails plus 1 video.
- **Low traffic start:** results come from consistent outreach, not one big push. Expect the first outside sign-ups to take a few weeks.
- **Credibility:** teachers want proof; pilots and quotes matter more than any post.
- **Discount reset:** moving from 25% to full price in 2027-28 may draw complaints; state the dates clearly everywhere.
- **Compliance:** much audience is under 18, so address parents too; honour unsubscribe; do not use Cambridge logos or imply endorsement; get consent for student testimonials.
- Cambridge syllabus changes from 2027 (see the free "What Changes from 2027" page) are a useful content and trust angle, as long as the lessons stay aligned.

## 10. Still open

1. Paddle discount ids for the 50% and 25% sales (and which plans: All-Access, Basic, Full, Teacher).
2. Does the friend also get a month free in the referral offer?
3. Exact exam end date for the 2027 sale end (currently 30 June 2027).

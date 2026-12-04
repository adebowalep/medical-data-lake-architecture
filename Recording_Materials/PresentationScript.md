# Presentation Script: Data Lake Value Proposition

Audience: the company's non-technical executive leadership. Goal: persuade them to approve a proof of concept.

Target length **6:39** (assignment maximum 7:00; rubric range 6:00-10:00). Word count about 898 at roughly 135 words per minute.

**How to use this script.** It is written to be spoken, not read. Practise it aloud three times, then record using your own words where they come more naturally; the rubric requires you to elaborate on the slides rather than read them word for word. Pause for a breath at each slide change. Figures quoted (8,000 facilities, 15 million files a day, 15-20% yearly growth, about 8 TB) come from the company profile. Latency and recovery numbers are proposed targets, so the script calls them targets.

---

## Slide 1: Title: Data Lake Value Proposition  (0:18, runs 0:00 to 0:18)

*Cue:* Smile, pause, then begin. Show slide 1.

Good morning, everyone. I'm Suleiman, the data architect asked to look into last week's outage. In the next few minutes I'll show you why a data lake is the right answer for us, and what I need you to decide.

## Slide 2: Why we are here  (0:52, runs 0:18 to 1:10)

*Cue:* Point to the three numbers as you say them.

Let me start with what happened. Last week, during our nightly processing, a surge of data crashed our one database server, and the whole service was offline for several hours. Picture a hospital manager trying to see which beds are free, or a nursing home that needs a compliance report, and our system simply wasn't there. This wasn't bad luck. We handle around fifteen million files a day for about eight thousand facilities, and that is growing fifteen to twenty percent a year. We have already upgraded that server to its maximum. Everything depends on one machine, one nightly window, and a restore that takes hours. More hardware won't fix that. The design has to change.

*Transition:* So what is the alternative?

## Slide 3: What is a data lake  (0:44, runs 1:10 to 1:54)

*Cue:* Gesture left to right across the three boxes.

A data lake is like one very large, very well organized storeroom for every kind of data we receive. Files from facilities, messages, records, all kept in their original form and safe, with a catalog that tells us what everything is. Different teams then use that same data for different jobs: live dashboards, compliance reports, deeper analysis, even machine learning, without making a new copy for each job. To be clear, it does not replace the record systems inside our customers' facilities. It is the foundation that takes in what they send us and turns it into insight reliably.

*Transition:* How does it actually work? Four layers.

## Slide 4: Components of a data lake: four layers  (0:57, runs 1:54 to 2:51)

*Cue:* Walk along the four cards; use the bed example throughout.

A data lake has four layers, and I'll follow one record through them. Say a nurse marks a bed as clean. First, ingestion is the front door. It receives the file and checks that it is complete and well formed. If many facilities send data at the same moment, the extra waits in line instead of crashing us. Second, storage is the vault. The original file is kept untouched, with copies in more than one place, so we can always go back and check. Third, processing is the kitchen. It cleans and organizes the data, either instantly or on a schedule. Fourth, serving is the counter. The facility sees that bed as available on its dashboard in about a minute, which is our target, not a promise yet.

*Transition:* You may ask: why not just buy a bigger warehouse?

## Slide 5: Data lake versus data warehouse  (0:54, runs 2:51 to 3:45)

*Cue:* Read only the bold words; explain the rest.

Many of you know the data warehouse, and it is very good at what it does. So why not simply buy a bigger one? Five differences matter for us. Data types: a warehouse wants neat tables, while our facilities send zip files, XML, text and messages. Structure: a warehouse shapes data before storing it, so every new file type means building a new pipeline. A lake stores first and shapes later. Work: a warehouse is built for fixed reports. A lake also handles live streams and machine learning. History: a lake keeps the originals, so when a rule changes we can reprocess rather than lose the past. And growth: a lake grows by adding ordinary machines, not by buying a bigger server.

*Transition:* So what does that mean for the business?

## Slide 6: Business value  (0:56, runs 3:45 to 4:41)

*Cue:* One benefit per card; link each to the outage or the growth numbers.

Now, what does this give the business? Four things, each tied to a problem we have today. One, fewer outages. Surges wait in line and the work is spread over many machines, so there is no single server to crash. Two, room to grow. We hold about eight terabytes now and expect around twenty percent more each year. We add capacity instead of redesigning. Three, faster answers. Instead of waiting for tomorrow's batch, bed availability and reports can refresh in seconds to minutes. Those are targets we will prove, not promises. Four, audit-ready compliance. Every number traces back to the original file, and access to patient data is controlled and logged. And because it is built on open standards, we are not locked into any vendor.

*Transition:* Here is the design behind those benefits.

## Slide 7: Data lake architecture (same diagram as the PDF)  (0:51, runs 4:41 to 5:32)

*Cue:* Trace the orange path, then the blue path, then the bottom bands.

This is the full design, the same diagram in your technical document. Data moves left to right through the four layers I just described. The orange line is the fast path for live bed status. The blue line carries files and history in bulk. Along the bottom, a catalog records what every dataset is and where it came from, security controls who sees what, and monitoring watches the health of everything. Every tool shown is open source, so we can change providers when we choose. The details and the alternatives we rejected are in the technical document; what I want you to see is that each layer has one clear job, and failures stay contained.

*Transition:* Now, how do we get there safely?

## Slide 8: Trade-offs, phases and the decision  (0:49, runs 5:32 to 6:21)

*Cue:* Slow down for the last sentence: the decision requested.

I want to be honest about the trade-offs. This has more moving parts than one database, so we need a skilled platform team and training. Near real-time means seconds to minutes, not instant. And technology alone doesn't make us compliant; we still need our processes and legal review. That is why I recommend four careful steps. Prove it with a small pilot. Run it side by side with today's system and compare the results. Move reports and history across. Then switch everyone over and retire the nightly batch. Each step has a checkpoint. What I'm asking today: approve the proof of concept, and name a platform lead and a security owner.

## Slide 9: Thank you  (0:18, runs 6:21 to 6:39)

*Cue:* Look at the camera; keep it short.

To close: the outage showed us that one server cannot carry eight thousand facilities. A data lake gives us a design that absorbs surges, grows with us, and earns our customers' trust. I'd be glad to take your questions. Thank you.

---

## Delivery tips

- Talk to one person (the CTO). Short sentences. Do not read slide text aloud; the audience can read it faster than you can say it.
- On slide 2 and slide 6, pause after each number so it lands.
- On slide 7 (diagram) trace the path with the mouse pointer: orange path first, blue path second, bottom bands last.
- If you run long, cut the optional sentences marked in PresentationTiming.md, not the final decision request.
- Do not claim guarantees. Use the words target, proposed and proof of concept.
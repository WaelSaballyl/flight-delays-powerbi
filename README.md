<p align="center"><b>English</b> · <a href="#arabic-version">العربية</a></p>

# Flight Delays: Where They Start and How Far They Travel

A Power BI report on 7.06 million US domestic flights, October 2025 to September 2026. It follows each aircraft through its day by tail number to see how one late departure turns into several.

![Overview page](images/overview.png)

## Key findings

23.4% of flights left 15 minutes late or more. In 49% of those cases the plane had already arrived late from its previous flight.

When an aircraft's first flight of the day leaves late, its second one leaves late 61% of the time. When the first leaves on time, it is 15%. Weather or a crowded airport could explain part of that, so I compared flights from the same airport, day, airline and three-hour block. The gap was still 57% against 22%.

A delay that starts between 5 and 11 in the morning goes on to delay about one more flight on average. By 8 in the evening it is close to zero, because the plane has few flights left.

Ground time makes a clear difference. After a late arrival, 95% of planes with 40 minutes or less on the schedule leave late again. With 76 to 90 minutes it is 55%.

If I had to pick where to add slack, I would start with morning flights on short turnarounds.

## Pages

**Knock-on**: how the rest of the day goes after a late or on-time start.

![Knock-on page](images/knock-on.png)

**Airports**: where delays start and how many later flights they reach.

![Airports page](images/airports.png)

**Causes**: reported delay minutes and cancellations.

![Causes page](images/causes.png)

**Aircraft day**: one plane, flight by flight. Right-click an airport on the Airports page and drill through to see the chains that started there. In the example, a 17 minute delay in Lihue was followed by ten more late flights.

![Aircraft day page](images/aircraft-day.png)

## How it was built

Python joins the 12 monthly files, works out time zones from the schedule itself and puts each aircraft's flights in order. A departure is a knock-on when it leaves 15+ minutes late and the same plane arrived 15+ minutes late just before. Any other late flight is a fresh delay, and it gets credit for the knock-ons that follow it.

The model is a star schema with one flight table and dimensions for date, airline, airport, ground time, cancellation reason and aircraft day, plus a small table for delay causes. Totals and breakdowns were checked against pandas.

The link between flights is an association. The comparison above removes much of the shared weather and congestion, not all of it. Causes are the minutes airlines report themselves.

## Open it

1. Download the twelve monthly files (October 2025 to September 2026) from [BTS](https://www.transtats.bts.gov/Tables.asp?QO_VQ=EFD), Reporting Carrier On-Time Performance.
2. Rename them to `2025_10.zip`, `2025_11.zip` and so on, put them in `raw/`, then run:

   ```
   python scripts/load.py raw work
   python scripts/chain.py work
   python scripts/export.py work data
   ```

3. Open `Flight_Delays.pbip` in Power BI Desktop, set the `DataFolder` parameter to your folder and refresh.

## Data

US Bureau of Transportation Statistics, Reporting Carrier On-Time Performance. This project is not affiliated with BTS.

---

<a id="arabic-version"></a>
<p align="center"><a href="#flight-delays-where-they-start-and-how-far-they-travel">English</a> · <b>العربية</b></p>

<div dir="rtl">

# تأخير الرحلات: أين يبدأ وإلى أين يصل

تقرير Power BI على 7.06 مليون رحلة داخلية في أمريكا، من أكتوبر 2025 إلى سبتمبر 2026. يتتبع التقرير كل طائرة خلال يومها برقم تسجيلها، ليوضح كيف تتحول رحلة متأخرة واحدة إلى عدة رحلات.

## أبرز النتائج

أقلعت 23.4% من الرحلات متأخرة 15 دقيقة أو أكثر. وفي 49% من هذه الحالات كانت الطائرة نفسها قد وصلت متأخرة من رحلتها السابقة.

إذا تأخرت أول رحلة للطائرة في اليوم، تتأخر الثانية في 61% من الحالات. وإذا أقلعت الأولى في موعدها، تنخفض النسبة إلى 15%. قد يكون الطقس أو ازدحام المطار جزءًا من السبب، لذلك قارنت رحلات من المطار نفسه واليوم والشركة والفترة نفسها (ثلاث ساعات)، وبقي الفرق واضحًا: 57% مقابل 22%.

التأخير الذي يبدأ بين 5 و11 صباحًا يؤخر بعده رحلة أخرى تقريبًا في المتوسط. ومن الثامنة مساءً يقترب الأثر من الصفر، لأن رحلات الطائرة المتبقية قليلة.

ولوقت التوقف على الأرض أثر واضح. بعد الوصول المتأخر، 95% من الطائرات التي جُدول لها 40 دقيقة أو أقل تقلع متأخرة مرة أخرى. ومع 76 إلى 90 دقيقة تنخفض النسبة إلى 55%.

لو كان القرار لي في إضافة وقت احتياطي، لبدأت برحلات الصباح ذات التوقف القصير.

## الصفحات

- **النظرة العامة**: التأخير حسب الساعة والشهر واليوم وشركة الطيران.
- **انتقال التأخير**: بقية يوم الطائرة بعد بداية متأخرة أو في الموعد.
- **المطارات**: أين يبدأ التأخير، وكم رحلة يصل إليها.
- **الأسباب**: دقائق التأخير المبلّغ عنها والرحلات الملغاة.
- **يوم الطائرة**: طائرة واحدة رحلة برحلة، ويمكن الوصول إليها من أي مطار عبر Drill through.

## كيف بُني

يجمع Python الملفات الشهرية، ويستنتج فروق التوقيت من الجدول نفسه، ثم يرتب رحلات كل طائرة. تُحسب الرحلة ضمن التأخير المنتقل إذا أقلعت متأخرة 15 دقيقة أو أكثر بعد وصول الطائرة نفسها متأخرة 15 دقيقة أو أكثر.

النموذج star schema بجدول رحلات واحد وجداول أبعاد للتاريخ والشركة والمطار ووقت التوقف وسبب الإلغاء ويوم الطائرة. وراجعت المجاميع والتفاصيل مقابل pandas.

العلاقة بين الرحلات ارتباط وليست إثباتًا كاملًا للسبب، ودقائق الأسباب هي ما تبلّغ عنه شركات الطيران بنفسها.

طريقة التشغيل ومصدر البيانات موضحان في القسم الإنجليزي.

</div>

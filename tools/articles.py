import re, os, sys
root = sys.argv[1]
U = 'https://chingtienfoundation.com/wp-content/uploads/'
idx = open(f'{root}/index.html').read()
head_fonts = re.search(r'<link rel="preconnect".*?rel="stylesheet">\n  <link rel="stylesheet" href="style.css">', idx, re.S).group(0).replace('href="style.css"', 'href="/style.css"')
header = re.search(r'  <header class="nav".*?</header>', idx, re.S).group(0)
header = header.replace('href="#top"', 'href="/"')
for a in ['about','programs','scholars','history','news','contact']:
    header = header.replace(f'href="#{a}"', f'href="/#{a}"')
footer = re.search(r'  <section class="donate".*?</footer>', idx, re.S).group(0)
footer = re.sub(r'href="#(\w+)"', r'href="/#\1"', footer)

def page(title, desc, body):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} – Ching Tien Foundation for Women</title>
  <meta name="description" content="{desc}">
  {head_fonts}
</head>
<body class="article-page">

{header}

{body}

{footer}

</body>
</html>
'''

medal = f'''  <article>
    <section class="article-hero">
      <div class="container narrow">
        <a href="/news/" class="back">← All news</a>
        <p class="eyebrow light">Featured · November 25, 2026</p>
        <h1>Ching Tien Receives Meritorious Service Medal</h1>
        <p class="article-sub">Awarded on behalf of the Governor General of Canada at Rideau Hall, Ottawa.</p>
      </div>
    </section>

    <div class="container article-feature">
      <img src="{U}2026/11/WhatsApp-Image-2026-11-25-at-22.02.12.jpeg" alt="Ching Tien receives the Meritorious Service Medal">
    </div>

    <div class="container narrow article-body">
      <section class="message">
        <div class="message-head">
          <img class="portrait-sm" src="{U}2026/11/Ashleigh-01.png" alt="The Executive Director">
          <div>
            <p class="eyebrow">A message from</p>
            <h2>The Executive Director</h2>
          </div>
        </div>
        <p>I am delighted to share Ching’s receipt of the Meritorious Service Medal, awarded on behalf of the Governor General of Canada. All of us who have supported Ching’s work over the years should feel proud of this important recognition.</p>
        <p>Working with Ching since 2018, I have had a front-row seat to her unwavering commitment to empowering women. She devotes countless hours to mentorship and emotional support. She is the mastermind behind our learning programs, and the embodiment of “Giving Back”, inspiring every woman we support to consider what she can do to make a meaningful impact.</p>
        <p>As Ching says, “Investing in Women is Investing in Our Collective Future”. To date, her efforts have touched <strong>over 2,000 women</strong>, and their collective impact is truly limitless.</p>
        <p>Please join me in congratulating Ching!</p>
      </section>

      <hr class="divider">

      <section class="message">
        <div class="message-head">
          <img class="portrait-sm" src="{U}2026/11/Ching-1.png" alt="Ching Tien">
          <div>
            <p class="eyebrow">A message from the Founder</p>
            <h2>A moment of honour, gratitude, and reflection</h2>
          </div>
        </div>
        <p>On October 29, I had the great honour of receiving the Meritorious Service Medal from the Governor General of Canada at a ceremony held at Rideau Hall in Ottawa.</p>
        <p>This recognition marks more than 20 years of my commitment to empowering young women through education and leadership opportunities, first through Educating Girls of Rural China (EGRC), which I founded in 2005, and now through the Ching Tien Foundation for Women.</p>
        <figure class="inline-photo">
          <img src="{U}2026/11/WhatsApp-Image-2026-11-25-at-22.02.14.jpeg" alt="Ching Tien at Rideau Hall after receiving the medal">
          <figcaption>Rideau Hall, Ottawa, October 29, 2026</figcaption>
        </figure>
        <p>Over these two decades, I have witnessed the remarkable transformation of young women who, given opportunities, have overcome adversity, become leaders and given back. Their determination and achievements have been my greatest inspiration.</p>
        <p>As an immigrant, I am particularly grateful to Canada, the wonderful country I call home. Canada has given me and my children opportunities to learn, grow, and build meaningful lives. My work has been my way of giving back to the country that has given us so much. Receiving this honour makes that commitment even more meaningful.</p>
        <p>I share this recognition with the thousands of young women whose journeys have inspired me, and with the generous donors, volunteers, and partners who have believed in and supported this mission over the years.</p>
        <p class="signature"><strong>Ching Tien</strong><br>Founder and President<br>Ching Tien Foundation for Women</p>
      </section>
    </div>

    <section class="pull-quote">
      <div class="container narrow">
        <span class="qmark" aria-hidden="true">”</span>
        <p>Investing in women is investing in our collective future.</p>
        <span class="cite">Ching Tien</span>
      </div>
    </section>

    <nav class="post-nav container narrow">
      <span></span>
      <a href="/news/new-scholars/"><small>Next article</small>Meet our Foundation’s New Scholars →</a>
    </nav>
  </article>'''

scholars = [
 ('Picture7.png','Thu Ngan Pham','Vietnam','KU Leuven University, Belgium','Advanced LL.M. in European and International Business Law',
  ['As a Ching Tien Master Scholar 2026, I am excited to join a community of aspiring women. Personally, my work revolves around a question: as laws governing new business models and technology evolve, who gets to formulate the rules, and who risks being left behind?',
   'At KU Leuven, I am studying how the legal frameworks for international business, global supply chains, and emerging technologies have developed, and how those models can be meaningfully adapted for Viet Nam and Southeast Asia. My long-term goal is to ensure that women and vulnerable groups are properly represented and accounted for in these law-making procedures. Being a Ching Tien Scholar is both my opportunity and commitment: to work hard, to advocate responsibly, and to pay it forward.']),
 ('Picture3.png','Kangying Cen','China','University of Toronto, Canada','Master of Psychospiritual Studies',
  ['Being a recipient of the Ching Tien Foundation’s scholarship means a lot to me. It is an opportunity to grow alongside a community of inspiring women who challenge and support one another in becoming compassionate leaders. In the years ahead, I envision bringing together the different threads of me, academic and professional experiences — psychological insight, creative practice, spiritual inquiry, and entrepreneurship — to develop community wellness initiatives that are both deeply human and thoughtfully designed. I see this scholarship not only impacts my education. I hope to grow as an emerging psychotherapist, as someone who will bring people, resources, and ideas together around shared social goals.']),
 ('Picture8.png','Jophen Lama','Nepal','Tufts University, USA','Master of Science in Cybersecurity and Public Policy',
  ['Receiving the Ching Tien Foundation’s scholarship is like having a support system throughout my graduate school journey. While the award contributes to lifting a certain financial burden, it is most assuring to be a part of the community that understands the importance of empowering women through education and has curated tools for our development. The graduate program is a challenging pursuit for me, because I am entering a new field – cybersecurity – with a background in public policy.',
   'I am looking forward to the mentorship provided by the Foundation, as I believe it will help me navigate my academic path and accelerate my career growth.']),
 ('Picture4.png','Le Lan Phuong','Vietnam','University of Pisa, Italy','Master of Science in Digital Intelligence and Change Management',
  ['Receiving the Ching Tien Foundation’s Scholarship means more than financial support. In fact, the journey itself has already changed how I see my own potential and the impact I can create. What inspires me most about the Foundation is the idea that supporting a woman is not only about helping her overcome challenges today, but also about investing in her potential to empower many others. I’m deeply grateful to the Foundation, not only for believing in my potential, but also for inspiring me to take responsibility to lead and help others.']),
 ('Picture2.png','Yiqin Zhong','China','Queen’s University, Canada','Master of Laws (LL.M.)',
  ['Receiving the Ching Tien Foundation’s scholarship means joining a community of women who lift one another up, far beyond financial support. As a law graduate from China beginning my LL.M. at Queen’s, I am learning to adapt to a new country and a new legal system, and I know how much it helps to have mentors and peers who understand that journey. I am especially excited about the mentorship, the learning sessions, and the giving back project, which will let me turn what I learn into something that benefits others. I hope to grow into a leader who lifts others as I rise.']),
]
cards = []
for img, name, country, uni, prog, paras in scholars:
    q = ''.join(f'<p>{"“" if i==0 else ""}{p}{"”" if i==len(paras)-1 else ""}</p>' for i,p in enumerate(paras))
    cards.append(f'''        <article class="scholar">
          <div class="scholar-id">
            <img src="{U}2026/11/{img}" alt="{name}">
            <h3>{name}</h3>
            <p class="country">{country}</p>
            <p class="uni">{uni}</p>
            <p class="prog">{prog}</p>
          </div>
          <blockquote class="scholar-quote">{q}</blockquote>
        </article>''')

new = f'''  <article>
    <section class="article-hero">
      <div class="container narrow">
        <a href="/news/" class="back">← All news</a>
        <p class="eyebrow light">Featured · November 5, 2026</p>
        <h1>Meet our Foundation’s New Scholars</h1>
        <p class="article-sub">Five new Master’s scholars from China, Vietnam and Nepal, now studying in Canada, the US, Italy and Belgium.</p>
      </div>
    </section>

    <div class="container article-feature">
      <img src="{U}2026/11/Photo-Collage.jpg" alt="Scholars at learning sessions and community activities">
    </div>

    <div class="container narrow article-body">
      <section class="message">
        <div class="message-head">
          <img class="portrait-sm" src="{U}2026/11/Ching-1.png" alt="Ching Tien">
          <div>
            <p class="eyebrow">A message from</p>
            <h2>The Founder</h2>
          </div>
        </div>
        <p>The seasonal change brings more news to share. Having recently completed the selection process, we welcome five new Master’s program scholarship recipients. The five successful scholars are from China, Vietnam and Nepal. Since September they have embarked on their exciting global study journeys in Canada, the US, Italy and Belgium.</p>
        <p>The scholarship recipients participate in our bi-weekly online learning and engage in their new communities, as an integral part of the Foundation’s mission. The program is designed to help these aspiring leaders gain a global perspective, develop critical thinking to engage in an increasingly complex world, and connect with their new communities through volunteer service.</p>
        <p>The scholarships we offer are an investment, the return on which is for these women to become leaders who give back and inspire others.</p>
        <p>Since 2025 the Foundation has recruited young women from seven different countries in Asia, each with diverse cultural and religious backgrounds. Through online and in-person interactions each cohort has gained deeper understanding of each other, built friendships and bonded in a common commitment to becoming leaders and giving back.</p>
        <p>We are pleased to introduce our five new scholars.</p>
        <p class="signature"><strong>Ching Tien</strong><br>Founder and President</p>
      </section>
    </div>

    <section class="pull-quote">
      <div class="container narrow">
        <span class="qmark" aria-hidden="true">”</span>
        <p>Investing in women is investing in our collective future.</p>
        <span class="cite">Ching Tien</span>
      </div>
    </section>

    <section class="section scholars-section">
      <div class="container">
        <p class="eyebrow center">Class of 2026</p>
        <h2 class="center">Our five new scholars</h2>
        <div class="scholar-list">
{chr(10).join(cards)}
        </div>
      </div>
    </section>

    <nav class="post-nav container narrow">
      <a href="/news/meritorious-service-medal/"><small>Previous article</small>← Ching Tien Receives Meritorious Service Medal</a>
      <span></span>
    </nav>
  </article>'''

for slug, title, desc, body in [
    ('meritorious-service-medal','Ching Tien Receives Meritorious Service Medal','Ching Tien receives the Meritorious Service Medal from the Governor General of Canada.', medal),
    ('new-scholars','Meet our Foundation’s New Scholars','Meet the five new Master’s scholars of the Ching Tien Foundation for Women.', new)]:
    os.makedirs(f'{root}/news/{slug}', exist_ok=True)
    open(f'{root}/news/{slug}/index.html','w').write(page(title, desc, body))
print('ok')

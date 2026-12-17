import re, os, sys, html
root = sys.argv[1]
U = 'https://chingtienfoundation.com/wp-content/uploads/2026/06/'
idx = open(f'{root}/index.html').read()
head_fonts = re.search(r'<link rel="preconnect".*?rel="stylesheet">\n  <link rel="stylesheet" href="style.css">', idx, re.S).group(0).replace('href="style.css"', 'href="/style.css"')
header = re.search(r'  <header class="nav".*?</header>', idx, re.S).group(0).replace('href="#top"', 'href="/"')
for a in ['about','programs','scholars','history','news','contact']:
    header = header.replace(f'href="#{a}"', f'href="/#{a}"')
footer = re.sub(r'href="#(\w+)"', r'href="/#\1"', re.search(r'  <section class="donate".*?</footer>', idx, re.S).group(0))

M = [
 ('2025','2025_Shanooz-768x1024.jpg','Shahnooz Hussain','Pakistan',['Emory Laney Graduate School, USA','Master of Development Practice']),
 ('2025','2025_Hadia-2-768x1024.jpg','Haadia Bibi','Hong Kong',['Royal Holloway University of London, UK','Master of Science in Clinical Psychology']),
 ('2025','2025_Chau-Anh_1.jpg','Chau-Anh Nguyen','Vietnam',['University of Oxford, UK','Master of Science in Evidence-Based Social Intervention and Policy Evaluation']),
 ('2025','2025_Yuchen-951x1024.jpg','Yuchen Jia','China',['University of British Columbia, Canada','Master of Science in Human Nutrition','*Recipient of Mackenzie Investments Scholarship']),
 ('2024','2024_Sijia-Li.jpg','Sijia Li','China',['University College Dublin, Ireland','Master of Science in Marketing','+Graduated 2025']),
 ('2024','2024_Vera-Sun-2-768x1024.jpg','Yaqi (Vera) Sun','China',['Ontario Tech University, Canada','Master of Business Analytics and Artificial Intelligence','+Graduated 2025']),
 ('2024','2024_Summer-Deng-2-768x1024.jpg','Xiajun Deng','China',['University of Toronto, Canada','Master of Science in Applied Computing, Artificial Intelligence concentration','*Recipient of Mackenzie Investments Scholarship','>Intern, Roche, Toronto']),
 ('2023','2023_Jessie-Huang-768x1024.jpg','Jessie Huang','China',['University of Nottingham, UK','Master of Educational Leadership & Management','+Graduated 2024','>Executive Assistant to the Founder and CEO of the World Academy for the Future of Women, US']),
 ('2023','2023_Huiming-Ma-768x1024.jpg','Huiming Ma','China',['University of British Columbia, Canada','Master of Education','+Graduated 2024','>Team Leader, YMCA afterschool program, Vancouver, Canada']),
]
UG = [
 ('2026','2026_Leoraine.jpeg','Leoraine De La Cruz','The Philippines',['Ateneo de Manila University','Bachelor of Arts, Political Science']),
 ('2026','2026_Katherine.jpeg','Katherine Zong','China',['China University of Petroleum','Petroleum Engineering']),
 ('2026','2026_Hazel.jpeg','Hazel Borlagdan','The Philippines',['Ateneo de Manila University','Bachelor of Science, Financial Management, Minor in Education']),
 ('2026','2026_Nahian.jpeg','Nahian Tasmim Orni','Bangladesh',['Asian University for Women (AUW)','Computer Science']),
 ('2026','2026_Roan.jpeg','Roan Jessa P. Bodino','The Philippines',['Ateneo de Manila University','Diplomacy and International Relations, East and Southeast Asian Studies']),
 ('2026','2026-Minjing.jpeg','Minjing Li','China',['Northwest Minzu University','Civil Engineering']),
 ('2026','2026_Lisa.jpeg','Lisa Rai','Hong Kong',['City University of Hong Kong','Accounting']),
 ('2026','2026_Erica-765x1024.jpeg','Erica Deliguer','The Philippines',['Ateneo de Manila University','Bachelor of Arts, English Literature']),
 ('2026','2026_Ekra.jpeg','Ekra Rahman Oakia','Bangladesh',['Asian University for Women (AUW)','Computer Science']),
 ('2025','2025_Yuting.jpg','Yuting Li','China',['Sias University, China','English','+Graduated 2024']),
 ('2025','2025_Jiayan.jpg','Jiayan Huang','China',['Yunnan University of Finance and Economics','Burmese']),
 ('2025','2025_Fatemah.jpg','Fatemah Mozafari','Afghanistan',['Asian University for Women, Bangladesh','Biological Science','+Graduated 2025']),
 ('2025','2025_Sadaf-Y.jpg','Sadaf Yaqobi','Afghanistan',['Asian University for Women, Bangladesh','Computer Science']),
 ('2025','2025_Sadaf-Riaz-570x1024.jpg','Sadaf Riaz','Hong Kong',['Hang Seng University of Hong Kong','Business Administration & Management','+Graduated 2025']),
 ('2025','2025_Zaib.jpg','Syeda Zaibunnissa','India',['Government Degree College for Women Begumpet, Osmania University','Applied Nutrition and Public Health, Psychology and Zoology','+Graduated 2025','>Customer Service Representative, Synchrony Bank, India']),
 ('2025','2025_Feixiang-742x1024.jpg','Feixiang Lv','China',['Sias University, China','English','+Graduated 2025']),
 ('2025','2025_Shokria.jpg','Shokria Muhsini','Afghanistan',['Asian University for Women, Bangladesh','Computer Science']),
 ('2024','2024_Haixia-Wang.jpeg','Haixia Wang','China',['Xi’an Foreign Languages University, China','English','+Graduated 2024','>Channel Management, Xiaomei International Retail, Beijing']),
 ('2024','2024_Xinyu-Zhang-1024x1024.jpeg','Xinyu Zhang','China',['Luoyang Normal University, China','Chemistry']),
 ('2024','2024_Jiazhi-Wu.jpeg','Jiazhi Wu','China',['Shandong University of Technology, China','Economics','+Graduated 2024','>Master’s candidate in Agriculture, Hainan University']),
 ('2024','2024_Wenjing-Ma-1015x1024.jpeg','Wenjing Ma','China',['Anhui Normal University, China','English','+Graduated 2024','>Teacher, Xi’an, China']),
 ('2024','2024_Xue-Peng-1016x1024.jpeg','Xue Peng','China',['Zhejiang University of Finance & Economics, China','English','+Graduated 2024','>Sales Representative, Decathlon, Hangzhou']),
 ('2024','2024_Jie-Ma-1024x1024.jpeg','Jie Ma','China',['Sias University, China','English','+Graduated 2024','>Editor, Weizhong Media Co, Shanghai']),
 ('2023','EN-768x1024.jpg','Echo Nan','China',['China University of Political Science & Law','Law','+Graduated 2023','>Paralegal, Junze Law Office, Beijing']),
]

def card(c):
    year, img, name, country, lines = c
    e = html.escape
    out = [f'<p class="uni">{e(lines[0])}</p>', f'<p class="prog">{e(lines[1])}</p>']
    badges = []
    for l in lines[2:]:
        if l[0] == '*': badges.append(f'<span class="badge">{e(l[1:])}</span>')
        elif l[0] == '+': badges.append(f'<span class="badge badge-grad">{e(l[1:])}</span>')
        elif l[0] == '>': out.append(f'<p class="now"><em>Now:</em> {e(l[1:])}</p>')
    b = f'<div class="badges">{"".join(badges)}</div>' if badges else ''
    return f'''          <article class="profile">
            <div class="profile-photo"><img src="{U}{img}" alt="{e(name)}" loading="lazy"></div>
            <div class="profile-body">
              <h3>{e(name)}</h3>
              <p class="country">{e(country)}</p>
              {out[0]}
              {out[1]}
              {b}
              {''.join(out[2:])}
            </div>
          </article>'''

def page(slug, title, sub, intro, people, other):
    years = sorted({p[0] for p in people}, reverse=True)
    countries = sorted({p[3] for p in people})
    sections = []
    for y in years:
        cohort = [p for p in people if p[0]==y]
        sections.append(f'''      <section class="cohort" id="cohort-{y}">
        <div class="cohort-head"><h2>{y} cohort</h2><span>{len(cohort)} scholar{"s" if len(cohort)!=1 else ""}</span></div>
        <div class="profile-grid">
{chr(10).join(card(p) for p in cohort)}
        </div>
      </section>''')
    jump = ' '.join(f'<a href="#cohort-{y}">{y}</a>' for y in years)
    body = f'''  <section class="article-hero program-hero">
    <div class="container narrow">
      <a href="/programs/" class="back">← Our programs</a>
      <p class="eyebrow light">Scholars</p>
      <h1>{title}</h1>
      <p class="article-sub">{sub}</p>
    </div>
  </section>

  <section class="program-stats">
    <div class="container impact-grid three">
      <div><strong>{len(people)}</strong><span>scholars</span></div>
      <div><strong>{len(years)}</strong><span>cohorts</span></div>
      <div><strong>{len(countries)}</strong><span>countries and regions</span></div>
    </div>
  </section>

  <div class="container narrow program-intro">
    {intro}
    <nav class="cohort-jump"><span>Jump to cohort:</span> {jump}</nav>
  </div>

  <div class="container program-list">
{chr(10).join(sections)}
  </div>

  <section class="other-program">
    <div class="container narrow center">
      <p class="eyebrow">Also see</p>
      <h2>{other[0]}</h2>
      <a href="{other[1]}" class="btn btn-outline-dark">Meet the scholars →</a>
    </div>
  </section>'''
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} – Ching Tien Foundation for Women</title>
  <meta name="description" content="{sub}">
  {head_fonts}
</head>
<body class="article-page">

{header}

{body}

{footer}

</body>
</html>
'''
    os.makedirs(f'{root}/{slug}', exist_ok=True)
    open(f'{root}/{slug}/index.html','w').write(doc)

page('masters','Masters Scholarship Program',
     'Supporting young women from Asia through graduate study at universities around the world.',
     '<p>Our Master’s scholars pursue advanced study in a global setting. Beyond funding, each scholar joins bi-weekly online learning, receives personal mentorship, and connects with her new community through volunteer service, culminating in a “Giving Back” project.</p>',
     M, ('Undergraduate Leadership Program','/undergraduate/'))
page('undergraduate','Undergraduate Leadership Program',
     'Leadership training, learning enrichment and a community of support for undergraduate women in Asia.',
     '<p>Our Undergraduate Leadership Program equips young women with the confidence and skills to lead. Through mentorship and peer-learning cohorts, scholars think critically about local and international issues, engage in cross-cultural dialogue, and gain hands-on leadership experience through volunteering and a “Giving Back” project.</p>',
     UG, ('Masters Scholarship Program','/masters/'))
print('ok')

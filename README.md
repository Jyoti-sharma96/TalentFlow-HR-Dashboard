# TalentFlow - HR Analytics Project

Ye mera HR analytics project hai. Isme do cheezein dekhi hain:
1. Employee attrition - log company kyun chhodte hain
2. Hiring funnel - applications se hire tak kahan rukawat aati hai

## Data kahan se liya

- Employee data IBM ka Kaggle dataset hai (1,470 employees).
  Ek baat clear kar dun - ye dataset IBM ne khud banaya hua sample data hai,
  kisi asli company ka data nahi hai. File wahi hai jo Kaggle par milti hai.
- Recruitment wala data maine khud banaya hai (5,000 applications), kyunki
  asli company ka ATS data public nahi milta.

## Mujhe kya mila

- Attrition 16.1% hai, matlab 237 log chhod kar gaye. Iska cost lagbhag $6.81M
  banta hai (har exit ko annual salary ka 50% mana hai).
- Sabse zyada attrition Sales Representative role mein hai - 39.8%.
- Jo log overtime karte hain unka attrition 30.5% hai, bina overtime walon
  ka sirf 10.4%. Ye mujhe sabse badi finding lagi.
- Jo log gaye unki salary bhi kam thi - median $3,202, rukne walon ki $5,204.
- Funnel mein 5,000 applications aayi, 749 hire hue. Time-to-hire median 37 din.
- Interview stage sabse slow hai, 51.9% log wahi atke.
- Referral se hire rate 31.1% raha, agency se sirf 4.6%. Matlab agency ke
  CVs ki quality kam thi.

## Tools

Python data saaf karne ke liye, SQL analysis ke liye, aur dashboard HTML mein
banaya hai. Power BI ke liye DAX measures docs folder mein diye hain, .pbix
file Power BI Desktop mein banti hai isliye yahan nahi hai.

## Kaise chalaye

```
pip install pandas numpy
python src/generate_data.py
python src/validate_qa.py
python src/load_db.py
python src/build_dashboard.py
```

Phir dashboard/index.html browser mein kholo.

## Folder structure

- data/ - raw aur saaf kiya hua data
- src/ - Python scripts
- sql/ - schema aur KPI views
- dashboard/ - HTML dashboard ke dono page
- docs/ - Power BI guide

## Kuch decisions jo maine liye

- Star schema rakha hai taaki ek hi employee do baar count na ho aur
  dashboard mein filter fast chale.
- Kharab rows delete nahi ki, alag quarantine folder mein rakhi hain reason
  ke saath, taaki baad mein check kar sakun ki galti kahan thi.
- Compa-ratio ke liye bahar ki market salary nahi thi, isliye usi role aur
  level ki median salary se compare kiya hai.

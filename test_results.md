# Test results - Company Policy Assistant

Model: llama3.2 · Embeddings: nomic-embed-text · Top-k: 4

| # | Question | Answer | Source shown | Expected source | Source OK | Answer OK | Time (s) |
|---|---|---|---|---|---|---|---|
| 1 | How many casual leaves do I get in a year? | Every employee gets 12 days of Casual Leave per calendar year. | Leave_Policy.pdf p.1 | Leave_Policy.pdf | Yes | Yes | 8.0 |
| 2 | Do I need a medical certificate for 3 days of sick leave? | As per the policy, if Sick Leave is taken for more than 2 consecutive days, a medical certificate from a registered doctor must be uploaded on HRMS within 3 days of returning to work.  Since you took 3 days of sick leave, you need a medical certificate. | Leave_Policy.pdf p.1 | Leave_Policy.pdf | Yes | Yes | 12.7 |
| 3 | How much earned leave can I carry forward? | As per the policy, Unused Earned Leave can be carried forward to the next year up to a maximum balance of 30 days. | Leave_Policy.pdf p.2 | Leave_Policy.pdf | Yes | Yes | 10.4 |
| 4 | What is the hotel limit for a Band B employee in Mumbai? | Band B (Senior Associates) are entitled to Up to Rs 6,000/night for hotel expenses in Tier-1 cities. | Travel_Policy.pdf p.1 | Travel_Policy.pdf | Yes | Yes | 10.3 |
| 5 | What is the daily allowance for international travel? | The company pays USD 60 per day for international travel. | Travel_Policy.pdf p.2 | Travel_Policy.pdf | Yes | Yes | 9.1 |
| 6 | How much is paid per km if I use my own car? | Mileage for using a personal vehicle is reimbursed at Rs 12 per km for a car and Rs 6 per km for a two-wheeler. | Travel_Policy.pdf p.2 | Travel_Policy.pdf | Yes | Yes | 9.4 |
| 7 | What is the deadline to submit an expense claim? | Claims must be submitted on the Expense Portal within 30 days of the expense date. | Reimbursement_Policy.pdf p.1 | Reimbursement_Policy.pdf | Yes | Yes | 8.4 |
| 8 | What is the limit for certification course reimbursement? | The company reimburses the fee for job-related certifications and courses up to Rs 50,000 per year. | Reimbursement_Policy.pdf p.2 | Reimbursement_Policy.pdf | Yes | Yes | 8.1 |
| 9 | How many days can I work from home per week? | Confirmed employees are allowed to work from home up to 2 days per week, on days agreed with their reporting manager. | Work_From_Home_Policy.pdf p.1 | Work_From_Home_Policy.pdf | Yes | Yes | 9.7 |
| 10 | What is the company's dress code on Fridays? | I could not find this in the company policy documents. Please contact the HR helpdesk at hr.helpdesk@nimbustech.example. | Not found | Not found | Yes | Yes | 10.8 |

**Correct source shown: 10/10 · Correct answer: 10/10**
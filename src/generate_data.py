import os
import csv
import json
import random
from datetime import date, timedelta

random.seed(42)

# 1. Create project folders automatically
FOLDERS = [
    "data/store",
    "data/school",
    "docs/store_ops_logs",
    "powerbi_report",
    "src",
]
for folder in FOLDERS:
    os.makedirs(folder, exist_ok=True)

# ==============================================================================
# PART 1: SMALL ONLINE STORE DATASET (Orders CSV + Messy Internal Ops Logs)
# ==============================================================================
cities = ["Karachi", "Lahore", "Islamabad", "Rawalpindi", "Faisalabad"]
couriers = ["SwiftPost", "MetroExpress"]
start_date = date(2026, 9, 1)  # Week 1: Sep 1-7 ... Week 7: Oct 13-19, 2026

store_rows = []
week7_swift_delayed = []
week7_metro_delayed = []
order_counter = 4100

for week_num in range(1, 9):
    week_label = f"Week {week_num}"
    week_start = start_date + timedelta(days=(week_num - 1) * 7)
    orders_this_week = random.randint(34, 42)

    for _ in range(orders_this_week):
        order_counter += 1
        order_id = f"ORD-26-{order_counter}"
        customer_id = f"CUST-{random.randint(1000, 9999)}"
        order_dt = week_start + timedelta(days=random.randint(0, 6))
        city = random.choice(cities)
        courier = random.choices(couriers, weights=[0.65, 0.35])[0]
        promised_days = 2
        order_value = round(random.uniform(28.0, 185.0), 2)

        # Week 7 spike: SwiftPost jumps to 4-7 days; MetroExpress mostly 2-4 days
        if week_num == 7:
            if courier == "SwiftPost":
                actual_days = random.choices([4, 5, 6, 7], weights=[0.2, 0.45, 0.25, 0.1])[0]
                week7_swift_delayed.append((order_id, actual_days))
            else:
                actual_days = random.choices([2, 3, 4], weights=[0.4, 0.4, 0.2])[0]
                if actual_days > promised_days:
                    week7_metro_delayed.append((order_id, actual_days))
        else:
            actual_days = random.choices([1, 2, 3], weights=[0.25, 0.60, 0.15])[0]

        status = "Delayed" if actual_days > promised_days else "Delivered"

        store_rows.append([
            order_id,
            customer_id,
            order_dt.isoformat(),
            week_label,
            city,
            courier,
            promised_days,
            actual_days,
            status,
            order_value,
        ])

with open("data/store/store_shipments.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "order_id",
        "customer_id",
        "order_date",
        "week_label",
        "destination_city",
        "courier_partner",
        "promised_days",
        "actual_delivery_days",
        "delivery_status",
        "order_value_usd",
    ])
    writer.writerows(store_rows)

# Pull real Week 7 delayed order IDs so tickets match the CSV 100%
s1, s2, s3, s4 = week7_swift_delayed[:4]
m1 = week7_metro_delayed[0] if week7_metro_delayed else ("ORD-26-NONE", 3)

# Messy Log 1: Backroom Packing WhatsApp Group Export
whatsapp_log = """[13/10/2026, 09:14 am] Tariq (Ops Lead): Morning team. Week 7 target is 38-40 dispatches/day. Keep scanning before 4pm cutoff.
[14/10/2026, 11:42 am] Bilal (Packing): guys both zebra thermal label printers in backroom B died after the voltage surge. cant print waybills
[14/10/2026, 12:05 pm] Tariq (Ops Lead): Use the backup laser printer on my desk for now and tape the slips manually
[14/10/2026, 03:50 pm] Bilal (Packing): manual taping is super slow, we only packed 14 orders today. 26 orders from today carrying over to tomorrow
[15/10/2026, 10:18 am] Sara (Inventory): Hamza and Daniyal both called in sick with flu today. Just me and Bilal on the packing tables
[15/10/2026, 05:30 pm] Bilal (Packing): backlog is at 55 unshipped parcels now. also SwiftPost rider never showed up for the 5pm pickup
[16/10/2026, 02:11 pm] Tariq (Ops Lead): New thermal printer and barcode scanner arrived. Clearing backlog over the weekend.
[20/10/2026, 10:05 am] Bilal (Packing): Week 8 started clean, zero backlog left on the floor.
"""
with open("docs/store_ops_logs/whatsapp_backroom_packing_oct.txt", "w", encoding="utf-8") as f:
    f.write(whatsapp_log)

# Messy Log 2: Courier Partner Delay Email Thread
courier_email = """From: dispatch-support@swiftpost.example
To: ops@northline-store.example
Date: Thu, 15 Oct 2026 18:44:12 +0500
Subject: RE: Missed Pickups & Transit Delays (Oct 13 - Oct 19 / Week 7)

Hi Tariq,

Confirming that our line-haul trucks between Karachi, Lahore, and Islamabad are currently delayed by 48 to 72 hours due to the inter-city highway transporter strike that started Tuesday night (Oct 13).

Additionally, our local pickup van assigned to your industrial block broke down on Oct 15 and Oct 16, so parcels staged at your backroom were not scanned into our hub until Saturday evening (Oct 17). Normal daily pickups resume Monday, Oct 19.

Regards,
Zeeshan Ahmed
Regional Dispatch Coordinator | SwiftPost
"""
with open("docs/store_ops_logs/courier_dispatch_emails_oct.txt", "w", encoding="utf-8") as f:
    f.write(courier_email)

# Messy Log 3: Customer Support Tickets linked to actual Week 7 CSV order IDs
support_tickets = f"""TICKET LOG EXPORT — FILTER: WEEK 7 (OCT 13 - OCT 19, 2026)
-----------------------------------------------------------------------
TKT-9014 | Order: {s1[0]} | Courier: SwiftPost | Issue: Customer upset, tracking stuck on "Label Created" before dispatch. Delivered in {s1[1]} days vs 2 promised.
TKT-9019 | Order: {s2[0]} | Courier: SwiftPost | Issue: Delivered in {s2[1]} days instead of 2. Customer asked for a shipping fee refund.
TKT-9025 | Order: {s3[0]} | Courier: SwiftPost | Issue: Parcel sat at local hub with zero movement during highway strike ({s3[1]} days total).
TKT-9031 | Order: {m1[0]} | Courier: MetroExpress | Issue: Minor delay ({m1[1]} days total) because order was packed late during printer outage.
TKT-9038 | Order: {s4[0]} | Courier: SwiftPost | Issue: Customer received order in {s4[1]} days, threatened chargeback if not compensated.
"""
with open("docs/store_ops_logs/customer_support_tickets_w7.txt", "w", encoding="utf-8") as f:
    f.write(support_tickets)

# Messy Log 4: Weekly Ops Standup Notes
standup_notes = """INTERNAL OPS STANDUP NOTES (WEEKS 5 - 8)
- Week 5 (Sep 29 - Oct 5): Smooth operations. Avg delivery ~2 days. No courier issues.
- Week 6 (Oct 6 - Oct 12): Normal volume. Restocked packaging boxes.
- Week 7 (Oct 13 - Oct 19): Major bottleneck. Two root causes: (1) Backroom thermal label printers failed on Oct 14 while 2 packers were out sick, creating a packing backlog; (2) SwiftPost missed pickups and suffered 48-72 hr transit delays due to the highway strike.
- Week 8 (Oct 20 - Oct 26): Shifted urgent volume to MetroExpress and replaced broken printers. Delivery speed returned to normal (~2 days).
"""
with open("docs/store_ops_logs/weekly_ops_standup_notes.txt", "w", encoding="utf-8") as f:
    f.write(standup_notes)

# ==============================================================================
# PART 2: SCHOOL ADMISSIONS & FEES DATASET (3 CSVs + Policy Text File)
# ==============================================================================
grades = ["Grade 1", "Grade 2", "Grade 3", "Grade 4", "Grade 5", "Grade 6", "Grade 7", "Grade 8"]
channels = ["Walk-In", "Social Media", "Parent Referral", "Website Form"]

students_rows = []
vouchers_rows = []
payments_rows = []
expected_overdue_with_penalty = 0.0

base_due_date = date(2026, 9, 10)

for i in range(1, 121):
    student_id = f"STU-26-{i:04d}"
    voucher_id = f"VCH-26-{5000 + i}"
    grade = random.choice(grades)
    channel = random.choice(channels)
    status = "Active"
    tuition_billed = random.choice([450.0, 500.0, 550.0, 600.0])

    # 85 paid on time, 15 overdue WITH approved waiver (exempt), 20 overdue WITHOUT waiver (5% penalty)
    if i <= 85:
        waiver = "No"
        days_past_due = 0
        pay_status = "Paid"
        paid_dt = (base_due_date - timedelta(days=random.randint(0, 5))).isoformat()
        amount_paid = tuition_billed
    elif i <= 100:
        waiver = "Yes"
        days_past_due = random.randint(18, 35)
        pay_status = "Overdue"
        paid_dt = ""
        amount_paid = 0.0
    else:
        waiver = "No"
        days_past_due = random.randint(16, 42)
        pay_status = "Overdue"
        paid_dt = ""
        amount_paid = 0.0
        expected_overdue_with_penalty += tuition_billed * 1.05

    students_rows.append([student_id, grade, channel, status, waiver])
    vouchers_rows.append([
        voucher_id,
        student_id,
        "Fall 2026",
        tuition_billed,
        base_due_date.isoformat(),
        days_past_due,
        pay_status,
    ])
    if amount_paid > 0:
        payments_rows.append([
            f"PAY-26-{8000 + i}",
            voucher_id,
            student_id,
            paid_dt,
            amount_paid,
            "Bank Transfer",
        ])

with open("data/school/students.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["student_id", "grade_level", "admission_channel", "enrollment_status", "installment_waiver"])
    writer.writerows(students_rows)

with open("data/school/fee_vouchers.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["voucher_id", "student_id", "term", "tuition_billed", "due_date", "days_past_due", "payment_status"])
    writer.writerows(vouchers_rows)

with open("data/school/payments.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["payment_id", "voucher_id", "student_id", "payment_date", "amount_paid", "payment_method"])
    writer.writerows(payments_rows)

school_policy = """OAKRIDGE ACADEMY — 2026 TUITION & LATE FEE POLICY (EFFECTIVE FALL 2026)
Document ID: POL-FIN-2026-04 | Status: ACTIVE

1. Standard Tuition Due Date
All Fall 2026 tuition vouchers are due on September 10, 2026.

2. Grace Period & 5% Late Penalty Rule
A 15-day grace period applies after the due date. Any voucher where days past due is strictly greater than 15 days incurs a flat 5% late penalty on top of the billed tuition (tuition_billed * 1.05).

3. Approved Installment Waiver Exemption
Students with an approved installment waiver are completely exempt from late penalties, even if days past due exceeds 15 days.

4. BI / Reporting Field Reference
For the Power BI measure named "Overdue Fees With Penalty", sum fee_vouchers[tuition_billed] * 1.05 strictly for rows where:
- fee_vouchers[days_past_due] > 15
- AND the related student record has students[installment_waiver] = "No"
"""
with open("docs/school_fee_policy_2026.txt", "w", encoding="utf-8") as f:
    f.write(school_policy)

# ==============================================================================
# PART 3: CLEAN LIGHT-MODE POWER BI THEME JSON
# ==============================================================================
clean_light_theme = {
    "name": "Clean Light Executive",
    "dataColors": [
        "#2563EB",
        "#0D9488",
        "#F97316",
        "#6366F1",
        "#10B981",
        "#E11D48",
        "#64748B",
        "#0284C7",
    ],
    "background": "#FFFFFF",
    "foreground": "#1E293B",
    "tableAccent": "#2563EB",
    "good": "#10B981",
    "neutral": "#64748B",
    "bad": "#EF4444",
    "textClasses": {
        "callout": {"fontSize": 32, "fontFace": "Segoe UI Semibold", "color": "#0F172A"},
        "title": {"fontSize": 13, "fontFace": "Segoe UI Semibold", "color": "#1E293B"},
        "header": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": "#334155"},
        "label": {"fontSize": 10, "fontFace": "Segoe UI", "color": "#475569"},
    },
    "visualStyles": {
        "*": {
            "*": {
                "background": [{"color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}],
                "border": [{"show": True, "color": {"solid": {"color": "#E2E8F0"}}, "radius": 8}],
                "visualHeader": [{"show": False}],
            }
        },
        "page": {
            "*": {
                "background": [{"color": {"solid": {"color": "#F8FAFC"}}, "transparency": 0}],
                "outspace": [{"color": {"solid": {"color": "#F1F5F9"}}, "transparency": 0}],
            }
        },
    },
}

with open("powerbi_report/clean_light_theme.json", "w", encoding="utf-8") as f:
    json.dump(clean_light_theme, f, indent=2)

# Print quick ground-truth verification numbers
w7_days = [r[7] for r in store_rows if r[3] == "Week 7"]
other_days = [r[7] for r in store_rows if r[3] != "Week 7"]

print("Generated files successfully:")
print(f" - Store shipments rows: {len(store_rows)}")
print(f"   * Normal weeks avg delivery: {sum(other_days)/len(other_days):.2f} days")
print(f"   * Week 7 avg delivery:       {sum(w7_days)/len(w7_days):.2f} days")
print(" - Store ops logs: 4 files in docs/store_ops_logs/")
print(f" - School rows: {len(students_rows)} students, {len(vouchers_rows)} vouchers, {len(payments_rows)} payments")
print(f" - Expected 'Overdue Fees With Penalty': ${expected_overdue_with_penalty:,.2f}")
print(" - Theme JSON: powerbi_report/clean_light_theme.json")
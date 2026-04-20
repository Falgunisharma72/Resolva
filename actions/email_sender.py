"""Send denial correspondence emails via Gmail SMTP with EY branding."""

import smtplib
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

GMAIL_USER = "your-email@gmail.com"          # Replace with your Gmail address
GMAIL_APP_PASSWORD = "xxxx xxxx xxxx xxxx"   # Replace with your Gmail App Password


def send_denial_email(customer_email, customer_name, deduction_id, amount,
                      deduction_type, days_open, reason_code, supporting_docs=None):
    """Send a denial correspondence email for an invalid deduction."""

    subject = f"Deduction Dispute — {deduction_id} — Supporting Documentation Enclosed"

    docs_list = []
    if supporting_docs:
        if supporting_docs.get("pod"):
            docs_list.append("Proof of Delivery (POD)")
        if supporting_docs.get("invoice"):
            docs_list.append("Invoice Copy")
        if supporting_docs.get("bol"):
            docs_list.append("Bill of Lading (BOL)")
    docs_html = "".join(f"<li>{d}</li>" for d in docs_list) if docs_list else "<li>Supporting documentation to follow</li>"

    html_body = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; border: 1px solid #e0e0e0; border-radius: 8px; overflow: hidden;">
        <div style="background: #2E2E38; padding: 20px 30px;">
            <span style="color: #FFE600; font-size: 36px; font-weight: bold;">EY</span>
            <span style="color: #C4C4CD; font-size: 12px; margin-left: 15px;">Deductions Management</span>
        </div>

        <div style="background: #E74C3C; padding: 8px 30px; color: white; font-size: 12px; font-weight: bold;">
            DEDUCTION DISPUTE — DOCUMENTATION ENCLOSED
        </div>

        <div style="background: #ffffff; padding: 30px;">
            <p style="color: #333; font-size: 15px;">Dear <strong>{customer_name}</strong>,</p>

            <p style="color: #555; font-size: 14px; line-height: 1.6;">
                We are writing to formally dispute the following deduction taken on your recent payment.
                After thorough review, we have determined this deduction to be invalid.
                Please find the supporting documentation below.
            </p>

            <table style="width: 100%; border-collapse: collapse; margin: 25px 0; border-radius: 6px; overflow: hidden;">
                <tr style="background: #2E2E38; color: #FFE600;">
                    <td colspan="2" style="padding: 12px 16px; font-weight: bold; font-size: 14px;">Deduction Details</td>
                </tr>
                <tr style="background: #f9f9f9;">
                    <td style="padding: 12px 16px; font-weight: 600; color: #555; width: 40%; border-bottom: 1px solid #eee;">Deduction ID</td>
                    <td style="padding: 12px 16px; color: #333; border-bottom: 1px solid #eee;">{deduction_id}</td>
                </tr>
                <tr>
                    <td style="padding: 12px 16px; font-weight: 600; color: #555; border-bottom: 1px solid #eee;">Amount Disputed</td>
                    <td style="padding: 12px 16px; color: #E74C3C; font-weight: bold; font-size: 16px; border-bottom: 1px solid #eee;">₹{amount:,.2f}</td>
                </tr>
                <tr style="background: #f9f9f9;">
                    <td style="padding: 12px 16px; font-weight: 600; color: #555; border-bottom: 1px solid #eee;">Deduction Type</td>
                    <td style="padding: 12px 16px; color: #333; border-bottom: 1px solid #eee;">{deduction_type}</td>
                </tr>
                <tr>
                    <td style="padding: 12px 16px; font-weight: 600; color: #555; border-bottom: 1px solid #eee;">Days Open</td>
                    <td style="padding: 12px 16px; color: #333; border-bottom: 1px solid #eee;">{days_open} days</td>
                </tr>
                <tr style="background: #f9f9f9;">
                    <td style="padding: 12px 16px; font-weight: 600; color: #555;">Reason Code</td>
                    <td style="padding: 12px 16px; color: #333;">{reason_code}</td>
                </tr>
            </table>

            <div style="background: #FFF3CD; border: 1px solid #FFE600; border-radius: 6px; padding: 15px; margin: 20px 0;">
                <p style="color: #856404; font-size: 13px; font-weight: 600; margin: 0 0 8px 0;">Enclosed Supporting Documents:</p>
                <ul style="color: #856404; font-size: 13px; margin: 0; padding-left: 20px; line-height: 1.8;">
                    {docs_html}
                </ul>
            </div>

            <p style="color: #555; font-size: 14px; line-height: 1.6;">
                Based on the enclosed documentation, we request that you reverse this deduction and
                process the repayment at your earliest convenience. If you have additional information
                supporting this deduction, please share it within 15 business days.
            </p>

            <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee;">
                <p style="color: #333; font-size: 14px; margin: 0;">Best regards,</p>
                <p style="color: #2E2E38; font-size: 14px; font-weight: bold; margin: 5px 0;">Deductions Management Team</p>
                <p style="color: #888; font-size: 12px; margin: 0;">EY Finance Operations</p>
            </div>
        </div>

        <div style="background: #2E2E38; padding: 15px 30px; text-align: center;">
            <p style="color: #FFE600; font-size: 18px; font-weight: bold; margin: 0 0 4px 0;">EY</p>
            <p style="color: #888; font-size: 10px; margin: 0;">
                Automated correspondence from EY Deductions Assistant (Resolva).<br>
                Building a better working world.
            </p>
        </div>
    </div>
    """

    msg = MIMEMultipart("alternative")
    msg["From"] = f"EY Deductions <{GMAIL_USER}>"
    msg["To"] = customer_email
    msg["Subject"] = subject
    msg.attach(MIMEText(f"Deduction Dispute: {deduction_id}, Amount: Rs.{amount:,.0f}, Type: {deduction_type}", "plain"))
    msg.attach(MIMEText(html_body, "html"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
            server.sendmail(GMAIL_USER, customer_email, msg.as_string())
        return {"status": "success", "message": f"Denial sent to {customer_email}"}
    except Exception as e:
        return {"status": "error", "message": f"Failed: {str(e)}"}

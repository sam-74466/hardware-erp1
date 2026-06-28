import webbrowser
import urllib.parse


class WhatsAppShare:

    @staticmethod
    def send_invoice(
        mobile,
        invoice_no,
        invoice_date,
        customer_name,
        items,
        subtotal,
        discount,
        tax,
        amount,
        balance_due,
        due_date,
        company_name="Pawar Hardware",
        company_gstin="",
        company_address="",
        company_phone=""
    ):

        try:
            # Clean mobile number
            mobile = str(mobile).replace(" ", "").replace("+91", "")

            # Build item list
            if items:
                items_text = "\n".join(
                    f"{i+1}. {item['name']} | Qty: {item['qty']} × ₹{item['rate']} = ₹{item['total']}"
                    for i, item in enumerate(items)
                )
            else:
                items_text = "No items"

            message = f"""
*{company_name}*
{company_address}
GSTIN: {company_gstin}
Phone: {company_phone}

Dear {customer_name},

Thank you for choosing us.

━━━━━━━━━━━━━━
*INVOICE DETAILS*
━━━━━━━━━━━━━━

Invoice No : {invoice_no}
Date       : {invoice_date}

*Items:*
{items_text}

━━━━━━━━━━━━━━
Subtotal     : ₹{subtotal}
Discount     : ₹{discount}
GST / Tax    : ₹{tax}

*TOTAL AMOUNT : ₹{amount}*

Balance Due : ₹{balance_due}
Due Date    : {due_date}
━━━━━━━━━━━━━━

Thank you for your business.

Regards,
*{company_name}*
"""

            encoded = urllib.parse.quote(message)

            url = (
                f"https://wa.me/91{mobile}"
                f"?text={encoded}"
            )

            webbrowser.open(url)
            return True

        except Exception as e:
            print("WhatsApp Invoice Error:", e)
            return False

    # ======================================================

    @staticmethod
    def send_quotation(
        mobile,
        quotation_no,
        quotation_date,
        customer_name,
        items,
        subtotal,
        discount,
        tax,
        amount,
        valid_till,
        company_name="Pawar Hardware",
        company_gstin="",
        company_address="",
        company_phone=""
    ):

        try:
            # Clean mobile number
            mobile = str(mobile).replace(" ", "").replace("+91", "")

            # Build item list
            if items:
                items_text = "\n".join(
                    f"{i+1}. {item['name']} | Qty: {item['qty']} × ₹{item['rate']} = ₹{item['total']}"
                    for i, item in enumerate(items)
                )
            else:
                items_text = "No items"

            message = f"""
*{company_name}*
{company_address}
GSTIN: {company_gstin}
Phone: {company_phone}

Dear {customer_name},

Please find your quotation details below.

━━━━━━━━━━━━━━
*QUOTATION*
━━━━━━━━━━━━━━

Quotation No : {quotation_no}
Date         : {quotation_date}

*Items:*
{items_text}

━━━━━━━━━━━━━━
Subtotal          : ₹{subtotal}
Discount          : ₹{discount}
GST / Tax         : ₹{tax}

*QUOTATION VALUE : ₹{amount}*

Valid Till : {valid_till}
━━━━━━━━━━━━━━

We look forward to serving you.

Regards,
*{company_name}*
"""

            encoded = urllib.parse.quote(message)

            url = (
                f"https://wa.me/91{mobile}"
                f"?text={encoded}"
            )

            webbrowser.open(url)
            return True

        except Exception as e:
            print("WhatsApp Quotation Error:", e)
            return False
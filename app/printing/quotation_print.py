from __future__ import annotations

import os
import webbrowser
from datetime import datetime


class QuotationPrint:

    # ── Company Info — edit here ──────────────────────────────────────────────
    COMPANY_NAME    = "Pawar Hardware"
    COMPANY_ADDRESS = "Nanded City, Pune, Maharashtra – 411041"
    COMPANY_PHONE   = "+91 98765 43210"
    COMPANY_EMAIL   = "pawar.hardware@gmail.com"
    COMPANY_GST     = "27AABCP1234Z1Z5"

    # ── Brand colours ─────────────────────────────────────────────────────────
    ORANGE     = "#F97316"
    LIGHT_BLUE = "#38BDF8"
    DARK_BG    = "#0F172A"
    MID_BG     = "#1E293B"
    BORDER     = "#334155"
    TEXT_MAIN  = "#F1F5F9"
    TEXT_SUB   = "#94A3B8"

    @classmethod
    def generate_html(cls, quotation) -> str:
        date_str  = (
            quotation.quotation_date.strftime("%d %B %Y")
            if quotation.quotation_date
            else datetime.now().strftime("%d %B %Y")
        )

        subtotal   = float(quotation.subtotal   or (float(quotation.rate or 0) * int(quotation.quantity or 0)))
        gst_pct    = float(quotation.gst_percent or 0)
        gst_amount = float(quotation.gst_amount  or round(subtotal * gst_pct / 100, 2))
        total      = float(quotation.total_amount or round(subtotal + gst_amount, 2))
        rate       = float(quotation.rate or 0)
        qty        = int(quotation.quantity or 0)

        status_color = {
            "Draft":     cls.LIGHT_BLUE,
            "Converted": "#22C55E",
            "Cancelled": "#EF4444",
        }.get(quotation.status or "Draft", cls.LIGHT_BLUE)

        notes_row = ""
        if getattr(quotation, "notes", None):
            notes_row = f"""
            <tr>
                <td colspan="5" style="
                    padding: 14px 16px;
                    background: {cls.MID_BG};
                    color: {cls.TEXT_SUB};
                    font-size: 13px;
                    border-top: 1px solid {cls.BORDER};
                    border-radius: 0 0 8px 8px;
                ">
                    <strong style="color:{cls.LIGHT_BLUE};">Notes:</strong>&nbsp;
                    {quotation.notes}
                </td>
            </tr>"""

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Quotation {quotation.quotation_no}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Segoe UI', Arial, sans-serif;
    background: {cls.DARK_BG};
    color: {cls.TEXT_MAIN};
    padding: 40px 24px;
    min-height: 100vh;
  }}
  .page {{
    max-width: 860px;
    margin: 0 auto;
    background: {cls.MID_BG};
    border: 1px solid {cls.BORDER};
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 24px 64px rgba(0,0,0,0.6);
  }}

  /* ── Header ── */
  .header {{
    background: linear-gradient(135deg, {cls.DARK_BG} 0%, #1a2540 100%);
    padding: 36px 40px 28px;
    border-bottom: 2px solid {cls.ORANGE};
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
  }}
  .brand-logo {{
    width: 52px; height: 52px;
    background: {cls.ORANGE};
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 26px;
    margin-bottom: 10px;
    line-height: 52px;
    text-align: center;
  }}
  .company-name {{
    font-size: 26px;
    font-weight: 800;
    color: {cls.TEXT_MAIN};
    letter-spacing: 0.5px;
  }}
  .company-name span {{ color: {cls.ORANGE}; }}
  .company-sub {{
    color: {cls.TEXT_SUB};
    font-size: 12px;
    margin-top: 4px;
    line-height: 1.6;
  }}
  .qt-badge {{
    text-align: right;
  }}
  .qt-label {{
    font-size: 11px;
    font-weight: 700;
    color: {cls.ORANGE};
    letter-spacing: 3px;
    text-transform: uppercase;
  }}
  .qt-no {{
    font-size: 28px;
    font-weight: 800;
    color: {cls.TEXT_MAIN};
    letter-spacing: 1px;
  }}
  .qt-date {{
    font-size: 12px;
    color: {cls.TEXT_SUB};
    margin-top: 6px;
  }}
  .status-badge {{
    display: inline-block;
    background: {status_color}22;
    color: {status_color};
    border: 1px solid {status_color};
    border-radius: 20px;
    padding: 3px 14px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-top: 8px;
    text-transform: uppercase;
  }}

  /* ── Info strip ── */
  .info-strip {{
    display: flex;
    gap: 0;
    border-bottom: 1px solid {cls.BORDER};
  }}
  .info-card {{
    flex: 1;
    padding: 20px 28px;
    border-right: 1px solid {cls.BORDER};
  }}
  .info-card:last-child {{ border-right: none; }}
  .info-title {{
    font-size: 9px;
    font-weight: 700;
    color: {cls.ORANGE};
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 8px;
  }}
  .info-name {{
    font-size: 15px;
    font-weight: 700;
    color: {cls.TEXT_MAIN};
    margin-bottom: 4px;
  }}
  .info-sub {{
    font-size: 12px;
    color: {cls.TEXT_SUB};
    line-height: 1.6;
  }}
  .info-sub a {{ color: {cls.LIGHT_BLUE}; text-decoration: none; }}

  /* ── Table ── */
  .table-wrap {{
    padding: 28px 32px;
  }}
  .table-title {{
    font-size: 10px;
    font-weight: 700;
    color: {cls.TEXT_SUB};
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 14px;
  }}
  table.items {{
    width: 100%;
    border-collapse: collapse;
    border-radius: 10px;
    overflow: hidden;
  }}
  table.items thead tr {{
    background: linear-gradient(90deg, {cls.ORANGE}22, {cls.LIGHT_BLUE}11);
    border-bottom: 2px solid {cls.ORANGE};
  }}
  table.items thead th {{
    padding: 12px 16px;
    text-align: left;
    font-size: 10px;
    font-weight: 700;
    color: {cls.ORANGE};
    letter-spacing: 1.5px;
    text-transform: uppercase;
  }}
  table.items thead th.right {{ text-align: right; }}
  table.items tbody tr {{
    border-bottom: 1px solid {cls.BORDER};
    transition: background 0.2s;
  }}
  table.items tbody tr:hover {{ background: {cls.DARK_BG}88; }}
  table.items td {{
    padding: 14px 16px;
    font-size: 13px;
    color: {cls.TEXT_MAIN};
    vertical-align: middle;
  }}
  table.items td.right {{ text-align: right; }}
  .product-cell {{ font-weight: 600; }}
  .product-hsn  {{ font-size: 11px; color: {cls.TEXT_SUB}; margin-top: 2px; }}

  /* ── Totals ── */
  .totals-section {{
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
  }}
  .totals-box {{
    width: 300px;
    background: {cls.DARK_BG};
    border: 1px solid {cls.BORDER};
    border-radius: 10px;
    overflow: hidden;
  }}
  .totals-row {{
    display: flex;
    justify-content: space-between;
    padding: 10px 18px;
    border-bottom: 1px solid {cls.BORDER};
    font-size: 13px;
    color: {cls.TEXT_SUB};
  }}
  .totals-row:last-child {{ border-bottom: none; }}
  .totals-row.grand {{
    background: linear-gradient(90deg, {cls.ORANGE}33, {cls.LIGHT_BLUE}22);
    padding: 14px 18px;
  }}
  .totals-row.grand .label {{
    font-size: 14px;
    font-weight: 700;
    color: {cls.ORANGE};
  }}
  .totals-row.grand .value {{
    font-size: 18px;
    font-weight: 800;
    color: {cls.LIGHT_BLUE};
  }}
  .totals-row .label {{ color: {cls.TEXT_SUB}; }}
  .totals-row .value {{ color: {cls.TEXT_MAIN}; font-weight: 600; }}

  /* ── Footer ── */
  .footer {{
    border-top: 1px solid {cls.BORDER};
    padding: 20px 32px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: {cls.DARK_BG}88;
  }}
  .footer-note {{
    font-size: 11px;
    color: {cls.TEXT_SUB};
    line-height: 1.6;
    max-width: 400px;
  }}
  .footer-note strong {{ color: {cls.ORANGE}; }}
  .sig-line {{
    text-align: right;
    font-size: 11px;
    color: {cls.TEXT_SUB};
  }}
  .sig-line .sig-name {{
    font-size: 14px;
    font-weight: 700;
    color: {cls.TEXT_MAIN};
    border-top: 1px solid {cls.BORDER};
    padding-top: 6px;
    margin-top: 30px;
  }}

  @media print {{
    body {{ background: white; padding: 0; }}
    .page {{ box-shadow: none; border: none; }}
  }}
</style>
</head>
<body>
<div class="page">

  <!-- Header -->
  <div class="header">
    <div>
      <div class="brand-logo">🔩</div>
      <div class="company-name">Pawar <span>Hardware</span></div>
      <div class="company-sub">
        {cls.COMPANY_ADDRESS}<br>
        📞 {cls.COMPANY_PHONE} &nbsp;|&nbsp; ✉ {cls.COMPANY_EMAIL}<br>
        GST: {cls.COMPANY_GST}
      </div>
    </div>
    <div class="qt-badge">
      <div class="qt-label">Quotation</div>
      <div class="qt-no">{quotation.quotation_no}</div>
      <div class="qt-date">Date: {date_str}</div>
      <div><span class="status-badge">{quotation.status or 'Draft'}</span></div>
    </div>
  </div>

  <!-- Info Strip -->
  <div class="info-strip">
    <div class="info-card">
      <div class="info-title">Bill To</div>
      <div class="info-name">{quotation.customer_name or '—'}</div>
      <div class="info-sub">
        📞 <a href="tel:{quotation.mobile}">{quotation.mobile or '—'}</a><br>
        {f'✉ {quotation.email}<br>' if getattr(quotation, 'email', None) else ''}
        {f'📍 {quotation.address}' if getattr(quotation, 'address', None) else ''}
      </div>
    </div>
    <div class="info-card">
      <div class="info-title">Payment Terms</div>
      <div class="info-name">Immediate</div>
      <div class="info-sub">
        Valid for 7 days from issue date.<br>
        Subject to stock availability.
      </div>
    </div>
    <div class="info-card">
      <div class="info-title">GST Details</div>
      <div class="info-name">{cls.COMPANY_GST}</div>
      <div class="info-sub">
        GST Rate: {gst_pct:.0f}%<br>
        All prices incl. GST
      </div>
    </div>
  </div>

  <!-- Items Table -->
  <div class="table-wrap">
    <div class="table-title">Item Details</div>
    <table class="items">
      <thead>
        <tr>
          <th>#</th>
          <th>Product / Description</th>
          <th class="right">Qty</th>
          <th class="right">Rate (₹)</th>
          <th class="right">GST %</th>
          <th class="right">Amount (₹)</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td style="color:{cls.TEXT_SUB}; font-size:12px;">01</td>
          <td>
            <div class="product-cell">{quotation.product_name or '—'}</div>
          </td>
          <td class="right">{qty}</td>
          <td class="right">₹{rate:,.2f}</td>
          <td class="right">{gst_pct:.0f}%</td>
          <td class="right" style="color:{cls.LIGHT_BLUE}; font-weight:700;">
            ₹{subtotal:,.2f}
          </td>
        </tr>
        {notes_row}
      </tbody>
    </table>

    <!-- Totals -->
    <div class="totals-section">
      <div class="totals-box">
        <div class="totals-row">
          <span class="label">Subtotal</span>
          <span class="value">₹{subtotal:,.2f}</span>
        </div>
        <div class="totals-row">
          <span class="label">GST ({gst_pct:.0f}%)</span>
          <span class="value">₹{gst_amount:,.2f}</span>
        </div>
        <div class="totals-row grand">
          <span class="label">Grand Total</span>
          <span class="value">₹{total:,.2f}</span>
        </div>
      </div>
    </div>
  </div>

  <!-- Footer -->
  <div class="footer">
    <div class="footer-note">
      <strong>Terms & Conditions:</strong><br>
      • Prices valid for 7 days from quotation date.<br>
      • Subject to availability of stock.<br>
      • Payment: Cash / UPI / Bank Transfer.<br>
      • Goods once sold will not be taken back.
    </div>
    <div class="sig-line">
      For <strong style="color:{cls.ORANGE};">Pawar Hardware</strong>
      <div class="sig-name">Authorised Signatory</div>
    </div>
  </div>

</div>
</body>
</html>"""
        return html

    @classmethod
    def print_quotation(cls, quotation) -> str:
        html     = cls.generate_html(quotation)
        filename = os.path.join(
            os.getcwd(), "quotations",
            f"Quotation_{quotation.quotation_no}.html"
        )
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, "w", encoding="utf-8") as f:
            f.write(html)
        webbrowser.open(f"file:///{os.path.abspath(filename)}")
        return filename

    @classmethod
    def get_whatsapp_url(cls, quotation) -> str:
        mobile = (quotation.mobile or "").strip().replace(" ", "")
        if not mobile.startswith("+"):
            mobile = "91" + mobile

        subtotal   = float(quotation.subtotal   or 0)
        gst_amount = float(quotation.gst_amount  or 0)
        total      = float(quotation.total_amount or 0)

        lines = [
            f"🔩 *PAWAR HARDWARE — QUOTATION*",
            f"━━━━━━━━━━━━━━━━━━━━━",
            f"📋 *Quotation No:* {quotation.quotation_no}",
            f"📅 *Date:* {quotation.quotation_date.strftime('%d-%m-%Y') if quotation.quotation_date else ''}",
            f"━━━━━━━━━━━━━━━━━━━━━",
            f"👤 *Customer:* {quotation.customer_name}",
            f"📦 *Product:* {quotation.product_name}",
            f"🔢 *Quantity:* {quotation.quantity}",
            f"💰 *Rate:* ₹{float(quotation.rate or 0):,.2f}",
            f"━━━━━━━━━━━━━━━━━━━━━",
            f"🧾 *Subtotal:* ₹{subtotal:,.2f}",
            f"📊 *GST ({float(quotation.gst_percent or 0):.0f}%):* ₹{gst_amount:,.2f}",
            f"✅ *Grand Total: ₹{total:,.2f}*",
            f"━━━━━━━━━━━━━━━━━━━━━",
            f"_Valid for 7 days. Thank you for your enquiry!_ 🙏",
            f"📞 {cls.COMPANY_PHONE}",
        ]
        message = "%0A".join(lines)
        return f"https://wa.me/{mobile}?text={message}"
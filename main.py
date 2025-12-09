

import streamlit as st
import pandas as pd
import os
from datetime import datetime, time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Page configuration
st.set_page_config(page_title="MSE Logistics - Request for Freight", layout="wide")

# Title
st.title("MSE Logistics - Request for Freight")
st.markdown("Fill out the form below and we'll provide you with a competitive freight quote")

# Excel file path
EXCEL_FILE = "freight_requests.xlsx"

# Email Configuration - You need to set these up
EMAIL_CONFIG = {
    "smtp_server": "smtp.gmail.com",  # For Gmail
    "smtp_port": 587,
    "sender_email": "rahpu880@gmail.com",  # Replace with your email
    "sender_password": "kaiw ggnf updx ufau",  # Replace with your app password
    "company_name": "MSE Logistics"
}

def send_email(recipient_email, subject, body_html):
    """Send email to the recipient"""
    try:
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = f"{EMAIL_CONFIG['company_name']} <{EMAIL_CONFIG['sender_email']}>"
        message["To"] = recipient_email
        
        # Attach HTML body
        html_part = MIMEText(body_html, "html")
        message.attach(html_part)
        
        # Send email
        with smtplib.SMTP(EMAIL_CONFIG["smtp_server"], EMAIL_CONFIG["smtp_port"]) as server:
            server.starttls()
            server.login(EMAIL_CONFIG["sender_email"], EMAIL_CONFIG["sender_password"])
            server.send_message(message)
        
        return True
    except Exception as e:
        st.error(f"Email error: {str(e)}")
        return False

def create_pickup_email_body(data):
    """Create HTML email body for pickup information"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background-color: #1e3a8a; color: white; padding: 20px; text-align: center; }}
            .content {{ background-color: #f9fafb; padding: 20px; margin-top: 20px; }}
            .info-row {{ margin: 10px 0; padding: 10px; background-color: white; border-left: 4px solid #1e3a8a; }}
            .label {{ font-weight: bold; color: #1e3a8a; }}
            .footer {{ margin-top: 20px; padding: 20px; text-align: center; color: #666; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>MSE Logistics - Pickup Confirmation</h1>
            </div>
            <div class="content">
                <h2>Thank you for your freight request!</h2>
                <p>We have received your pickup information. Here are the details you submitted:</p>
                
                <div class="info-row">
                    <span class="label">Shipper Business Name:</span> {data['Shipper_Business_Name']}
                </div>
                <div class="info-row">
                    <span class="label">Pickup Address:</span> {data['Pickup_Address']}, {data['Pickup_City']}, {data['Pickup_State']} {data['Pickup_ZIP']}
                </div>
                <div class="info-row">
                    <span class="label">Pickup Date & Time:</span> {data['Pickup_Date']} at {data['Pickup_Time']} {'(ASAP)' if data['Pickup_ASAP'] == 'Yes' else ''}
                </div>
                <div class="info-row">
                    <span class="label">Shipper Name:</span> {data['Shipper_Name']}
                </div>
                <div class="info-row">
                    <span class="label">Shipper Phone:</span> {data['Shipper_Phone']}
                </div>
                {f'<div class="info-row"><span class="label">Special Instructions:</span> {data["Pickup_Description"]}</div>' if data['Pickup_Description'] else ''}
                
                <p style="margin-top: 20px;">We will contact you shortly with a competitive freight quote.</p>
            </div>
            <div class="footer">
                <p>This is an automated confirmation email from MSE Logistics.</p>
                <p>Submitted on: {data['Submission_Timestamp']}</p>
            </div>
        </div>
    </body>
    </html>
    """

def create_delivery_email_body(data):
    """Create HTML email body for delivery information"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background-color: #1e3a8a; color: white; padding: 20px; text-align: center; }}
            .content {{ background-color: #f9fafb; padding: 20px; margin-top: 20px; }}
            .info-row {{ margin: 10px 0; padding: 10px; background-color: white; border-left: 4px solid #1e3a8a; }}
            .label {{ font-weight: bold; color: #1e3a8a; }}
            .footer {{ margin-top: 20px; padding: 20px; text-align: center; color: #666; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>MSE Logistics - Delivery Confirmation</h1>
            </div>
            <div class="content">
                <h2>Delivery Information Received</h2>
                <p>Here are the delivery details you submitted:</p>
                
                <div class="info-row">
                    <span class="label">Consignee Business Name:</span> {data['Consignee_Business_Name']}
                </div>
                <div class="info-row">
                    <span class="label">Delivery Address:</span> {data['Delivery_Address']}, {data['Delivery_City']}, {data['Delivery_State']} {data['Delivery_ZIP']}
                </div>
                <div class="info-row">
                    <span class="label">Delivery Date & Time:</span> {data['Delivery_Date']} at {data['Delivery_Time']} {'(ASAP)' if data['Delivery_ASAP'] == 'Yes' else ''}
                </div>
                <div class="info-row">
                    <span class="label">Receiver Name:</span> {data['Receiver_Name']}
                </div>
                <div class="info-row">
                    <span class="label">Receiver Phone:</span> {data['Receiver_Phone']}
                </div>
                {f'<div class="info-row"><span class="label">Special Instructions:</span> {data["Delivery_Description"]}</div>' if data['Delivery_Description'] else ''}
                
                <p style="margin-top: 20px;">We will process your delivery request and contact you shortly.</p>
            </div>
            <div class="footer">
                <p>This is an automated confirmation email from MSE Logistics.</p>
                <p>Submitted on: {data['Submission_Timestamp']}</p>
            </div>
        </div>
    </body>
    </html>
    """

def create_items_email_body(data):
    """Create HTML email body for items information"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background-color: #1e3a8a; color: white; padding: 20px; text-align: center; }}
            .content {{ background-color: #f9fafb; padding: 20px; margin-top: 20px; }}
            .info-row {{ margin: 10px 0; padding: 10px; background-color: white; border-left: 4px solid #1e3a8a; }}
            .label {{ font-weight: bold; color: #1e3a8a; }}
            .footer {{ margin-top: 20px; padding: 20px; text-align: center; color: #666; font-size: 12px; }}
            .handling-units {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 10px; }}
            .badge {{ background-color: #1e3a8a; color: white; padding: 5px 10px; border-radius: 5px; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>MSE Logistics - Items Confirmation</h1>
            </div>
            <div class="content">
                <h2>Item Details Received</h2>
                <p>Here are the item details you submitted:</p>
                
                <div class="info-row">
                    <span class="label">Description:</span> {data['Item_Description']}
                </div>
                {f'<div class="info-row"><span class="label">PO Number:</span> {data["Item_PO_Number"]}</div>' if data['Item_PO_Number'] else ''}
                <div class="info-row">
                    <span class="label">Quantity:</span> {data['Item_Units']} {data['Item_Unit_Type']}(s) - {data['Item_Pieces']} pieces
                </div>
                <div class="info-row">
                    <span class="label">Weight:</span> {data['Item_Weight_lbs']} lbs
                </div>
                <div class="info-row">
                    <span class="label">Dimensions:</span> {data['Item_Length_in']}" L × {data['Item_Width_in']}" W × {data['Item_Height_in']}" H
                </div>
                {f'<div class="info-row"><span class="label">Class:</span> {data["Item_Class"]}</div>' if data['Item_Class'] else ''}
                {f'<div class="info-row"><span class="label">NMFC:</span> {data["Item_NMFC"]}</div>' if data['Item_NMFC'] else ''}
                
                <div class="info-row">
                    <span class="label">Handling Requirements:</span>
                    <div class="handling-units">
                        {f'<span class="badge">Fragile</span>' if data['Item_Fragile'] == 'Yes' else ''}
                        {f'<span class="badge">Hazmat</span>' if data['Item_Hazmat'] == 'Yes' else ''}
                        {f'<span class="badge">Used</span>' if data['Item_Used'] == 'Yes' else ''}
                        {f'<span class="badge">Machinery</span>' if data['Item_Machinery'] == 'Yes' else ''}
                        {f'<span class="badge">Lift Gate Required</span>' if data['Item_Lift_Gate'] == 'Yes' else ''}
                        {f'<span class="badge">Fork Lift Required</span>' if data['Item_Fork_Lift'] == 'Yes' else ''}
                    </div>
                </div>
                
                {f'<div class="info-row"><span class="label">EPN Numbers:</span> {data["Item_EPN_Numbers"]}</div>' if data['Item_EPN_Numbers'] else ''}
                
                <p style="margin-top: 20px;">We will review your item specifications and prepare a quote.</p>
            </div>
            <div class="footer">
                <p>This is an automated confirmation email from MSE Logistics.</p>
                <p>Submitted on: {data['Submission_Timestamp']}</p>
            </div>
        </div>
    </body>
    </html>
    """

def create_service_email_body(data):
    """Create HTML email body for service information"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background-color: #1e3a8a; color: white; padding: 20px; text-align: center; }}
            .content {{ background-color: #f9fafb; padding: 20px; margin-top: 20px; }}
            .info-row {{ margin: 10px 0; padding: 10px; background-color: white; border-left: 4px solid #1e3a8a; }}
            .label {{ font-weight: bold; color: #1e3a8a; }}
            .footer {{ margin-top: 20px; padding: 20px; text-align: center; color: #666; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>MSE Logistics - Service Information</h1>
            </div>
            <div class="content">
                <h2>Service Preferences Received</h2>
                <p>Here are the service details you submitted:</p>
                
                {f'<div class="info-row"><span class="label">Service Type:</span> {data["Service_Type"]}</div>' if data['Service_Type'] else ''}
                {f'<div class="info-row"><span class="label">Special Instructions:</span> {data["Special_Instructions"]}</div>' if data['Special_Instructions'] else ''}
                
                <p style="margin-top: 20px;">We will consider your service preferences when preparing your quote.</p>
            </div>
            <div class="footer">
                <p>This is an automated confirmation email from MSE Logistics.</p>
                <p>Submitted on: {data['Submission_Timestamp']}</p>
            </div>
        </div>
    </body>
    </html>
    """

def load_existing_data(sheet_name):
    """Load existing data from Excel file if it exists"""
    if os.path.exists(EXCEL_FILE):
        try:
            return pd.read_excel(EXCEL_FILE, sheet_name=sheet_name)
        except:
            return pd.DataFrame()
    return pd.DataFrame()

def save_to_excel(data_dict, sheet_name):
    """Save form data to Excel sheet, creating columns if they don't exist"""
    # Load existing data from the specific sheet
    existing_df = load_existing_data(sheet_name)
    
    # Create a new row as DataFrame
    new_row = pd.DataFrame([data_dict])
    
    # If file exists, append the new row
    if not existing_df.empty:
        # Ensure all columns from new_row exist in existing_df
        for col in new_row.columns:
            if col not in existing_df.columns:
                existing_df[col] = None
        
        # Ensure all columns from existing_df exist in new_row
        for col in existing_df.columns:
            if col not in new_row.columns:
                new_row[col] = None
        
        # Reorder new_row columns to match existing_df
        new_row = new_row[existing_df.columns]
        
        # Concatenate
        updated_df = pd.concat([existing_df, new_row], ignore_index=True)
    else:
        updated_df = new_row
    
    # Save to Excel with multiple sheets
    if os.path.exists(EXCEL_FILE):
        with pd.ExcelWriter(EXCEL_FILE, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
            updated_df.to_excel(writer, sheet_name=sheet_name, index=False)
    else:
        with pd.ExcelWriter(EXCEL_FILE, engine='openpyxl') as writer:
            updated_df.to_excel(writer, sheet_name=sheet_name, index=False)
    
    return True

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs(["📦 Pickup Information", "🚚 Delivery Information", "📋 Items to Ship", "⚙️ Service Information"])

# ==================== TAB 1: PICKUP INFORMATION ====================
with tab1:
    st.header("Pickup Information")
    
    with st.form("pickup_form"):
        col1, col2 = st.columns(2)
        with col1:
            shipper_business_name = st.text_input("Shipper Business Name*", placeholder="Enter shipper business name")
        
        pickup_address = st.text_input("Pickup Address*", placeholder="Enter pickup address")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            pickup_city = st.text_input("City*", placeholder="City", key="pickup_city")
        with col2:
            pickup_state = st.text_input("State*", placeholder="State", key="pickup_state")
        with col3:
            pickup_zip = st.text_input("ZIP Code*", placeholder="ZIP", key="pickup_zip")
        
        col1, col2 = st.columns(2)
        with col1:
            pickup_date = st.date_input("Pickup Date*")
        with col2:
            col_time, col_asap = st.columns([3, 1])
            with col_time:
                pickup_time = st.time_input("Pickup Time*")
            with col_asap:
                pickup_asap = st.checkbox("ASAP", key="pickup_asap")
        
        col1, col2 = st.columns(2)
        with col1:
            shipper_name = st.text_input("Shipper Name*", placeholder="Enter shipper name")
        with col2:
            shipper_email = st.text_input("Shipper Email (Optional)", placeholder="Enter shipper email")
        
        shipper_phone = st.text_input("Shipper Phone*", placeholder="Enter shipper phone")
        
        pickup_description = st.text_area("Pickup Description (Optional)", 
                                         placeholder="Any special pickup instructions or notes",
                                         height=100)
        
        # Submit button
        submitted_pickup = st.form_submit_button("Submit Pickup Information", use_container_width=True)
        
        if submitted_pickup:
            # Validate required fields
            if not all([shipper_business_name, pickup_address, pickup_city, pickup_state, 
                       pickup_zip, shipper_name, shipper_phone]):
                st.error("Please fill in all required fields marked with *")
            else:
                # Prepare data dictionary
                data_dict = {
                    "Submission_Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Shipper_Business_Name": shipper_business_name,
                    "Pickup_Address": pickup_address,
                    "Pickup_City": pickup_city,
                    "Pickup_State": pickup_state,
                    "Pickup_ZIP": pickup_zip,
                    "Pickup_Date": pickup_date.strftime("%Y-%m-%d"),
                    "Pickup_Time": pickup_time.strftime("%H:%M"),
                    "Pickup_ASAP": "Yes" if pickup_asap else "No",
                    "Shipper_Name": shipper_name,
                    "Shipper_Email": shipper_email,
                    "Shipper_Phone": shipper_phone,
                    "Pickup_Description": pickup_description,
                }
                
                try:
                    save_to_excel(data_dict, "Pickup_Information")
                    st.success("✅ Pickup Information submitted successfully!")
                    
                    # Send email if email is provided
                    if shipper_email:
                        with st.spinner("Sending confirmation email..."):
                            email_body = create_pickup_email_body(data_dict)
                            if send_email(shipper_email, "MSE Logistics - Pickup Information Confirmation", email_body):
                                st.success(f"📧 Confirmation email sent to {shipper_email}")
                            else:
                                st.warning("⚠️ Data saved but email could not be sent. Please check email configuration.")
                    
                    st.balloons()
                except Exception as e:
                    st.error(f"❌ Error saving data: {str(e)}")

# ==================== TAB 2: DELIVERY INFORMATION ====================
with tab2:
    st.header("Delivery Information")
    
    with st.form("delivery_form"):
        consignee_business_name = st.text_input("Consignee Business Name*", 
                                               placeholder="Enter consignee business name")
        
        delivery_address = st.text_input("Delivery Address*", placeholder="Enter delivery address")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            delivery_city = st.text_input("City*", placeholder="City", key="delivery_city")
        with col2:
            delivery_state = st.text_input("State*", placeholder="State", key="delivery_state")
        with col3:
            delivery_zip = st.text_input("ZIP Code*", placeholder="ZIP", key="delivery_zip")
        
        col1, col2 = st.columns(2)
        with col1:
            delivery_date = st.date_input("Delivery Date*")
        with col2:
            col_time, col_asap = st.columns([3, 1])
            with col_time:
                delivery_time = st.time_input("Delivery Time*")
            with col_asap:
                delivery_asap = st.checkbox("ASAP", key="delivery_asap")
        
        col1, col2 = st.columns(2)
        with col1:
            receiver_name = st.text_input("Receiver Name*", placeholder="Enter receiver name")
        with col2:
            receiver_email = st.text_input("Receiver Email (Optional)", placeholder="Enter receiver email")
        
        receiver_phone = st.text_input("Receiver Phone*", placeholder="Enter receiver phone")
        
        delivery_description = st.text_area("Delivery Description (Optional)", 
                                           placeholder="Any special delivery instructions or notes",
                                           height=100)
        
        # Submit button
        submitted_delivery = st.form_submit_button("Submit Delivery Information", use_container_width=True)
        
        if submitted_delivery:
            if not all([consignee_business_name, delivery_address, delivery_city, 
                       delivery_state, delivery_zip, receiver_name, receiver_phone]):
                st.error("Please fill in all required fields marked with *")
            else:
                data_dict = {
                    "Submission_Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Consignee_Business_Name": consignee_business_name,
                    "Delivery_Address": delivery_address,
                    "Delivery_City": delivery_city,
                    "Delivery_State": delivery_state,
                    "Delivery_ZIP": delivery_zip,
                    "Delivery_Date": delivery_date.strftime("%Y-%m-%d"),
                    "Delivery_Time": delivery_time.strftime("%H:%M"),
                    "Delivery_ASAP": "Yes" if delivery_asap else "No",
                    "Receiver_Name": receiver_name,
                    "Receiver_Email": receiver_email,
                    "Receiver_Phone": receiver_phone,
                    "Delivery_Description": delivery_description,
                }
                
                try:
                    save_to_excel(data_dict, "Delivery_Information")
                    st.success("✅ Delivery Information submitted successfully!")
                    
                    # Send email if email is provided
                    if receiver_email:
                        with st.spinner("Sending confirmation email..."):
                            email_body = create_delivery_email_body(data_dict)
                            if send_email(receiver_email, "MSE Logistics - Delivery Information Confirmation", email_body):
                                st.success(f"📧 Confirmation email sent to {receiver_email}")
                            else:
                                st.warning("⚠️ Data saved but email could not be sent. Please check email configuration.")
                    
                    st.balloons()
                except Exception as e:
                    st.error(f"❌ Error saving data: {str(e)}")

# ==================== TAB 3: ITEMS TO SHIP ====================
with tab3:
    st.header("Items to Ship")
    
    with st.form("items_form"):
        # Add email field for items form
        item_contact_email = st.text_input("Contact Email (Optional) 📧", 
                                          placeholder="Enter email to receive confirmation",
                                          key="item_email")
        
        st.subheader("Item 1")
        
        item_description = st.text_area("Description*", placeholder="Describe the item", 
                                       height=100, key="item_desc_1")
        
        item_po_number = st.text_input("PO Number#", placeholder="Enter PO Number", key="item_po_1")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            item_units = st.text_input("Units*", placeholder="Enter units", key="item_units_1")
        with col2:
            item_unit_type = st.selectbox("Unit Type*", 
                                         ["Select Type", "Pallet", "Box", "Crate", "Container"],
                                         key="item_type_1")
        with col3:
            item_pieces = st.number_input("Pieces*", min_value=1, value=1, key="item_pieces_1")
        with col4:
            item_weight = st.number_input("Weight (lbs)*", min_value=0.0, step=0.1, key="item_weight_1")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            item_length = st.number_input("Length (in)*", min_value=0.0, step=0.1, key="item_length_1")
        with col2:
            item_width = st.number_input("Width (in)*", min_value=0.0, step=0.1, key="item_width_1")
        with col3:
            item_height = st.number_input("Height (in)*", min_value=0.0, step=0.1, key="item_height_1")
        with col4:
            item_class = st.selectbox("Class (Optional)", 
                                     ["Select class", "50", "55", "60", "65", "70", "77.5", "85", "92.5", "100", "110", "125", "150", "175", "200", "250", "300", "400", "500"],
                                     key="item_class_1")
        
        item_nmfc = st.text_input("NMFC (Optional)", placeholder="NMFC (Optional)", key="item_nmfc_1")
        
        st.markdown("**Handling Unit**")
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        with col1:
            item_fragile = st.checkbox("Fragile", key="item_fragile_1")
        with col2:
            item_hazmat = st.checkbox("Hazmat", key="item_hazmat_1")
        with col3:
            item_used = st.checkbox("Used", key="item_used_1")
        with col4:
            item_machinery = st.checkbox("Machinery", key="item_machinery_1")
        with col5:
            item_lift_gate = st.checkbox("Arrange Lift Gate", key="item_lift_gate_1")
        with col6:
            item_fork_lift = st.checkbox("Arrange Fork Lift", key="item_fork_lift_1")
        
        item_epn = st.text_area("EPN Numbers# (Optional)", 
                               placeholder="Please enter relevant EPNs for these",
                               height=80, key="item_epn_1")
        
        # Submit button
        submitted_items = st.form_submit_button("Submit Items Information", use_container_width=True)
        
        if submitted_items:
            if not all([item_description, item_units, item_pieces, item_weight, 
                       item_length, item_width, item_height]) or item_unit_type == "Select Type":
                st.error("Please fill in all required fields marked with *")
            else:
                data_dict = {
                    "Submission_Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Contact_Email": item_contact_email,
                    "Item_Description": item_description,
                    "Item_PO_Number": item_po_number,
                    "Item_Units": item_units,
                    "Item_Unit_Type": item_unit_type,
                    "Item_Pieces": item_pieces,
                    "Item_Weight_lbs": item_weight,
                    "Item_Length_in": item_length,
                    "Item_Width_in": item_width,
                    "Item_Height_in": item_height,
                    "Item_Class": item_class if item_class != "Select class" else "",
                    "Item_NMFC": item_nmfc,
                    "Item_Fragile": "Yes" if item_fragile else "No",
                    "Item_Hazmat": "Yes" if item_hazmat else "No",
                    "Item_Used": "Yes" if item_used else "No",
                    "Item_Machinery": "Yes" if item_machinery else "No",
                    "Item_Lift_Gate": "Yes" if item_lift_gate else "No",
                    "Item_Fork_Lift": "Yes" if item_fork_lift else "No",
                    "Item_EPN_Numbers": item_epn,
                }
                
                try:
                    save_to_excel(data_dict, "Items_to_Ship")
                    st.success("✅ Items Information submitted successfully!")
                    
                    # Send email if email is provided
                    if item_contact_email:
                        with st.spinner("Sending confirmation email..."):
                            email_body = create_items_email_body(data_dict)
                            if send_email(item_contact_email, "MSE Logistics - Items Information Confirmation", email_body):
                                st.success(f"📧 Confirmation email sent to {item_contact_email}")
                            else:
                                st.warning("⚠️ Data saved but email could not be sent. Please check email configuration.")
                    
                    st.balloons()
                except Exception as e:
                    st.error(f"❌ Error saving data: {str(e)}")

# ==================== TAB 4: SERVICE INFORMATION ====================
with tab4:
    st.header("Service Information (Optional)")
    
    with st.form("service_form"):
        # Add email field for service form
        service_contact_email = st.text_input("Contact Email (Optional) 📧", 
                                             placeholder="Enter email to receive confirmation",
                                             key="service_email")
        
        service_type = st.selectbox("Service Type (Optional)", 
                                   ["Select service type (optional)", "Standard", "Express", "Overnight", "Economy"])
        
        special_instructions = st.text_area("Special Instructions (Optional)", 
                                           placeholder="Any special handling requirements or delivery instructions",
                                           height=100)
        
        # Submit button
        submitted_service = st.form_submit_button("Submit Service Information", use_container_width=True)
        
        if submitted_service:
            data_dict = {
                "Submission_Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Contact_Email": service_contact_email,
                "Service_Type": service_type if service_type != "Select service type (optional)" else "",
                "Special_Instructions": special_instructions
            }
            
            try:
                save_to_excel(data_dict, "Service_Information")
                st.success("✅ Service Information submitted successfully!")
                
                # Send email if email is provided
                if service_contact_email:
                    with st.spinner("Sending confirmation email..."):
                        email_body = create_service_email_body(data_dict)
                        if send_email(service_contact_email, "MSE Logistics - Service Information Confirmation", email_body):
                            st.success(f"📧 Confirmation email sent to {service_contact_email}")
                        else:
                            st.warning("⚠️ Data saved but email could not be sent. Please check email configuration.")
                
                st.balloons()
            except Exception as e:
                st.error(f"❌ Error saving data: {str(e)}")

# ==================== SIDEBAR ====================
st.sidebar.title("📊 Data Summary")

# Email Configuration Status
st.sidebar.markdown("### ⚙️ Email Configuration")
if EMAIL_CONFIG["sender_email"] == "your-email@gmail.com":
    st.sidebar.error("❌ Email not configured")
    with st.sidebar.expander("📧 Setup Instructions"):
        st.markdown("""
        **To enable email notifications:**
        
        1. Open the script file
        2. Find `EMAIL_CONFIG` dictionary
        3. Replace these values:
           - `sender_email`: Your Gmail address
           - `sender_password`: Your App Password
        
        **Gmail App Password Setup:**
        1. Go to Google Account settings
        2. Security → 2-Step Verification (enable it)
        3. Search for "App passwords"
        4. Generate password for "Mail"
        5. Use that 16-character password
        
        **Alternative Email Services:**
        - **Outlook:** smtp.office365.com:587
        - **Yahoo:** smtp.mail.yahoo.com:587
        - **Other:** Check your provider's SMTP settings
        """)
else:
    st.sidebar.success("✅ Email configured")

st.sidebar.markdown("---")

# Display record counts for each sheet
sheet_names = ["Pickup_Information", "Delivery_Information", "Items_to_Ship", "Service_Information"]
for sheet in sheet_names:
    df = load_existing_data(sheet)
    if not df.empty:
        st.sidebar.success(f"{sheet.replace('_', ' ')}: {len(df)} records")
    else:
        st.sidebar.info(f"{sheet.replace('_', ' ')}: 0 records")

st.sidebar.markdown("---")

# View data buttons
st.sidebar.markdown("### 📋 View Data")
for sheet in sheet_names:
    if st.sidebar.button(f"View {sheet.replace('_', ' ')}"):
        df = load_existing_data(sheet)
        if not df.empty:
            st.sidebar.dataframe(df)
        else:
            st.sidebar.warning(f"No data in {sheet.replace('_', ' ')}")

# Sidebar - Dummy Data for Testing
st.sidebar.markdown("---")
st.sidebar.markdown("### 🧪 Test Data")

with st.sidebar.expander("Pickup Information Test Data"):
    st.markdown("""
    - Shipper Business Name: `Acme Manufacturing Inc`
    - Pickup Address: `1234 Industrial Blvd`
    - City: `Los Angeles`
    - State: `CA`
    - ZIP: `90001`
    - Pickup Date: `12/15/2024`
    - Pickup Time: `09:00 AM`
    - Shipper Name: `John Smith`
    - Shipper Email: `john.smith@acme.com`
    - Shipper Phone: `(310) 555-1234`
    - Pickup Description: `Loading dock available. Please call 30 mins before arrival.`
    """)

with st.sidebar.expander("Delivery Information Test Data"):
    st.markdown("""
    - Consignee Business Name: `TechCorp Industries`
    - Delivery Address: `5678 Commerce Drive`
    - City: `Chicago`
    - State: `IL`
    - ZIP: `60601`
    - Delivery Date: `12/18/2024`
    - Delivery Time: `02:00 PM`
    - Receiver Name: `Sarah Johnson`
    - Receiver Email: `sarah.j@techcorp.com`
    - Receiver Phone: `(312) 555-5678`
    - Delivery Description: `Requires lift gate. Deliver to warehouse B.`
    """)

with st.sidebar.expander("Items to Ship Test Data"):
    st.markdown("""
    - Contact Email: `test@example.com`
    - Description: `Industrial machinery parts - CNC components`
    - PO Number: `PO-2024-1156`
    - Units: `3`
    - Unit Type: `Pallet`
    - Pieces: `3`
    - Weight: `850.5`
    - Length: `48`
    - Width: `40`
    - Height: `60`
    - Class: `70`
    - NMFC: `133580-03`
    - Check: Fragile, Machinery, Arrange Lift Gate
    - EPN Numbers: `EPN-7892, EPN-7893, EPN-7894`
    """)

with st.sidebar.expander("Service Information Test Data"):
    st.markdown("""
    - Contact Email: `test@example.com`
    - Service Type: `Standard`
    - Special Instructions: `Handle with care. Temperature sensitive equipment. Keep dry.`
    """)


















# import streamlit as st
# import pandas as pd
# import os
# from datetime import datetime, time

# # Page configuration
# st.set_page_config(page_title="MSE Logistics - Request for Freight", layout="wide")

# # Title
# st.title("MSE Logistics - Request for Freight")
# st.markdown("Fill out the form below and we'll provide you with a competitive freight quote")

# # Excel file path
# EXCEL_FILE = "freight_requests.xlsx"

# def load_existing_data(sheet_name):
#     """Load existing data from Excel file if it exists"""
#     if os.path.exists(EXCEL_FILE):
#         try:
#             return pd.read_excel(EXCEL_FILE, sheet_name=sheet_name)
#         except:
#             return pd.DataFrame()
#     return pd.DataFrame()

# def save_to_excel(data_dict, sheet_name):
#     """Save form data to Excel sheet, creating columns if they don't exist"""
#     # Load existing data from the specific sheet
#     existing_df = load_existing_data(sheet_name)
    
#     # Create a new row as DataFrame
#     new_row = pd.DataFrame([data_dict])
    
#     # If file exists, append the new row
#     if not existing_df.empty:
#         # Ensure all columns from new_row exist in existing_df
#         for col in new_row.columns:
#             if col not in existing_df.columns:
#                 existing_df[col] = None
        
#         # Ensure all columns from existing_df exist in new_row
#         for col in existing_df.columns:
#             if col not in new_row.columns:
#                 new_row[col] = None
        
#         # Reorder new_row columns to match existing_df
#         new_row = new_row[existing_df.columns]
        
#         # Concatenate
#         updated_df = pd.concat([existing_df, new_row], ignore_index=True)
#     else:
#         updated_df = new_row
    
#     # Save to Excel with multiple sheets
#     if os.path.exists(EXCEL_FILE):
#         with pd.ExcelWriter(EXCEL_FILE, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
#             updated_df.to_excel(writer, sheet_name=sheet_name, index=False)
#     else:
#         with pd.ExcelWriter(EXCEL_FILE, engine='openpyxl') as writer:
#             updated_df.to_excel(writer, sheet_name=sheet_name, index=False)
    
#     return True

# # Create tabs
# tab1, tab2, tab3, tab4 = st.tabs(["📦 Pickup Information", "🚚 Delivery Information", "📋 Items to Ship", "⚙️ Service Information"])

# # ==================== TAB 1: PICKUP INFORMATION ====================
# with tab1:
#     st.header("Pickup Information")
    
#     with st.form("pickup_form"):
#         col1, col2 = st.columns(2)
#         with col1:
#             shipper_business_name = st.text_input("Shipper Business Name*", placeholder="Enter shipper business name")
        
#         pickup_address = st.text_input("Pickup Address*", placeholder="Enter pickup address")
        
#         col1, col2, col3 = st.columns(3)
#         with col1:
#             pickup_city = st.text_input("City*", placeholder="City", key="pickup_city")
#         with col2:
#             pickup_state = st.text_input("State*", placeholder="State", key="pickup_state")
#         with col3:
#             pickup_zip = st.text_input("ZIP Code*", placeholder="ZIP", key="pickup_zip")
        
#         col1, col2 = st.columns(2)
#         with col1:
#             pickup_date = st.date_input("Pickup Date*")
#         with col2:
#             col_time, col_asap = st.columns([3, 1])
#             with col_time:
#                 pickup_time = st.time_input("Pickup Time*")
#             with col_asap:
#                 pickup_asap = st.checkbox("ASAP", key="pickup_asap")
        
#         col1, col2 = st.columns(2)
#         with col1:
#             shipper_name = st.text_input("Shipper Name*", placeholder="Enter shipper name")
#         with col2:
#             shipper_email = st.text_input("Shipper Email (Optional)", placeholder="Enter shipper email")
        
#         shipper_phone = st.text_input("Shipper Phone*", placeholder="Enter shipper phone")
        
#         pickup_description = st.text_area("Pickup Description (Optional)", 
#                                          placeholder="Any special pickup instructions or notes",
#                                          height=100)
        
#         # Submit button
#         submitted_pickup = st.form_submit_button("Submit Pickup Information", use_container_width=True)
        
#         if submitted_pickup:
#             # Validate required fields
#             if not all([shipper_business_name, pickup_address, pickup_city, pickup_state, 
#                        pickup_zip, shipper_name, shipper_phone]):
#                 st.error("Please fill in all required fields marked with *")
#             else:
#                 # Prepare data dictionary
#                 data_dict = {
#                     "Submission_Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
#                     "Shipper_Business_Name": shipper_business_name,
#                     "Pickup_Address": pickup_address,
#                     "Pickup_City": pickup_city,
#                     "Pickup_State": pickup_state,
#                     "Pickup_ZIP": pickup_zip,
#                     "Pickup_Date": pickup_date.strftime("%Y-%m-%d"),
#                     "Pickup_Time": pickup_time.strftime("%H:%M"),
#                     "Pickup_ASAP": "Yes" if pickup_asap else "No",
#                     "Shipper_Name": shipper_name,
#                     "Shipper_Email": shipper_email,
#                     "Shipper_Phone": shipper_phone,
#                     "Pickup_Description": pickup_description,
#                 }
                
#                 try:
#                     save_to_excel(data_dict, "Pickup_Information")
#                     st.success("✅ Pickup Information submitted successfully!")
#                     st.balloons()
#                 except Exception as e:
#                     st.error(f"❌ Error saving data: {str(e)}")

# # ==================== TAB 2: DELIVERY INFORMATION ====================
# with tab2:
#     st.header("Delivery Information")
    
#     with st.form("delivery_form"):
#         consignee_business_name = st.text_input("Consignee Business Name*", 
#                                                placeholder="Enter consignee business name")
        
#         delivery_address = st.text_input("Delivery Address*", placeholder="Enter delivery address")
        
#         col1, col2, col3 = st.columns(3)
#         with col1:
#             delivery_city = st.text_input("City*", placeholder="City", key="delivery_city")
#         with col2:
#             delivery_state = st.text_input("State*", placeholder="State", key="delivery_state")
#         with col3:
#             delivery_zip = st.text_input("ZIP Code*", placeholder="ZIP", key="delivery_zip")
        
#         col1, col2 = st.columns(2)
#         with col1:
#             delivery_date = st.date_input("Delivery Date*")
#         with col2:
#             col_time, col_asap = st.columns([3, 1])
#             with col_time:
#                 delivery_time = st.time_input("Delivery Time*")
#             with col_asap:
#                 delivery_asap = st.checkbox("ASAP", key="delivery_asap")
        
#         col1, col2 = st.columns(2)
#         with col1:
#             receiver_name = st.text_input("Receiver Name*", placeholder="Enter receiver name")
#         with col2:
#             receiver_email = st.text_input("Receiver Email (Optional)", placeholder="Enter receiver email")
        
#         receiver_phone = st.text_input("Receiver Phone*", placeholder="Enter receiver phone")
        
#         delivery_description = st.text_area("Delivery Description (Optional)", 
#                                            placeholder="Any special delivery instructions or notes",
#                                            height=100)
        
#         # Submit button
#         submitted_delivery = st.form_submit_button("Submit Delivery Information", use_container_width=True)
        
#         if submitted_delivery:
#             if not all([consignee_business_name, delivery_address, delivery_city, 
#                        delivery_state, delivery_zip, receiver_name, receiver_phone]):
#                 st.error("Please fill in all required fields marked with *")
#             else:
#                 data_dict = {
#                     "Submission_Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
#                     "Consignee_Business_Name": consignee_business_name,
#                     "Delivery_Address": delivery_address,
#                     "Delivery_City": delivery_city,
#                     "Delivery_State": delivery_state,
#                     "Delivery_ZIP": delivery_zip,
#                     "Delivery_Date": delivery_date.strftime("%Y-%m-%d"),
#                     "Delivery_Time": delivery_time.strftime("%H:%M"),
#                     "Delivery_ASAP": "Yes" if delivery_asap else "No",
#                     "Receiver_Name": receiver_name,
#                     "Receiver_Email": receiver_email,
#                     "Receiver_Phone": receiver_phone,
#                     "Delivery_Description": delivery_description,
#                 }
                
#                 try:
#                     save_to_excel(data_dict, "Delivery_Information")
#                     st.success("✅ Delivery Information submitted successfully!")
#                     st.balloons()
#                 except Exception as e:
#                     st.error(f"❌ Error saving data: {str(e)}")

# # ==================== TAB 3: ITEMS TO SHIP ====================
# with tab3:
#     st.header("Items to Ship")
    
#     with st.form("items_form"):
#         st.subheader("Item 1")
        
#         item_description = st.text_area("Description*", placeholder="Describe the item", 
#                                        height=100, key="item_desc_1")
        
#         item_po_number = st.text_input("PO Number#", placeholder="Enter PO Number", key="item_po_1")
        
#         col1, col2, col3, col4 = st.columns(4)
#         with col1:
#             item_units = st.text_input("Units*", placeholder="Enter units", key="item_units_1")
#         with col2:
#             item_unit_type = st.selectbox("Unit Type*", 
#                                          ["Select Type", "Pallet", "Box", "Crate", "Container"],
#                                          key="item_type_1")
#         with col3:
#             item_pieces = st.number_input("Pieces*", min_value=1, value=1, key="item_pieces_1")
#         with col4:
#             item_weight = st.number_input("Weight (lbs)*", min_value=0.0, step=0.1, key="item_weight_1")
        
#         col1, col2, col3, col4 = st.columns(4)
#         with col1:
#             item_length = st.number_input("Length (in)*", min_value=0.0, step=0.1, key="item_length_1")
#         with col2:
#             item_width = st.number_input("Width (in)*", min_value=0.0, step=0.1, key="item_width_1")
#         with col3:
#             item_height = st.number_input("Height (in)*", min_value=0.0, step=0.1, key="item_height_1")
#         with col4:
#             item_class = st.selectbox("Class (Optional)", 
#                                      ["Select class", "50", "55", "60", "65", "70", "77.5", "85", "92.5", "100", "110", "125", "150", "175", "200", "250", "300", "400", "500"],
#                                      key="item_class_1")
        
#         item_nmfc = st.text_input("NMFC (Optional)", placeholder="NMFC (Optional)", key="item_nmfc_1")
        
#         st.markdown("**Handling Unit**")
#         col1, col2, col3, col4, col5, col6 = st.columns(6)
#         with col1:
#             item_fragile = st.checkbox("Fragile", key="item_fragile_1")
#         with col2:
#             item_hazmat = st.checkbox("Hazmat", key="item_hazmat_1")
#         with col3:
#             item_used = st.checkbox("Used", key="item_used_1")
#         with col4:
#             item_machinery = st.checkbox("Machinery", key="item_machinery_1")
#         with col5:
#             item_lift_gate = st.checkbox("Arrange Lift Gate", key="item_lift_gate_1")
#         with col6:
#             item_fork_lift = st.checkbox("Arrange Fork Lift", key="item_fork_lift_1")
        
#         item_epn = st.text_area("EPN Numbers# (Optional)", 
#                                placeholder="Please enter relevant EPNs for these",
#                                height=80, key="item_epn_1")
        
#         # Submit button
#         submitted_items = st.form_submit_button("Submit Items Information", use_container_width=True)
        
#         if submitted_items:
#             if not all([item_description, item_units, item_pieces, item_weight, 
#                        item_length, item_width, item_height]) or item_unit_type == "Select Type":
#                 st.error("Please fill in all required fields marked with *")
#             else:
#                 data_dict = {
#                     "Submission_Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
#                     "Item_Description": item_description,
#                     "Item_PO_Number": item_po_number,
#                     "Item_Units": item_units,
#                     "Item_Unit_Type": item_unit_type,
#                     "Item_Pieces": item_pieces,
#                     "Item_Weight_lbs": item_weight,
#                     "Item_Length_in": item_length,
#                     "Item_Width_in": item_width,
#                     "Item_Height_in": item_height,
#                     "Item_Class": item_class if item_class != "Select class" else "",
#                     "Item_NMFC": item_nmfc,
#                     "Item_Fragile": "Yes" if item_fragile else "No",
#                     "Item_Hazmat": "Yes" if item_hazmat else "No",
#                     "Item_Used": "Yes" if item_used else "No",
#                     "Item_Machinery": "Yes" if item_machinery else "No",
#                     "Item_Lift_Gate": "Yes" if item_lift_gate else "No",
#                     "Item_Fork_Lift": "Yes" if item_fork_lift else "No",
#                     "Item_EPN_Numbers": item_epn,
#                 }
                
#                 try:
#                     save_to_excel(data_dict, "Items_to_Ship")
#                     st.success("✅ Items Information submitted successfully!")
#                     st.balloons()
#                 except Exception as e:
#                     st.error(f"❌ Error saving data: {str(e)}")

# # ==================== TAB 4: SERVICE INFORMATION ====================
# with tab4:
#     st.header("Service Information (Optional)")
    
#     with st.form("service_form"):
#         service_type = st.selectbox("Service Type (Optional)", 
#                                    ["Select service type (optional)", "Standard", "Express", "Overnight", "Economy"])
        
#         special_instructions = st.text_area("Special Instructions (Optional)", 
#                                            placeholder="Any special handling requirements or delivery instructions",
#                                            height=100)
        
#         # Submit button
#         submitted_service = st.form_submit_button("Submit Service Information", use_container_width=True)
        
#         if submitted_service:
#             data_dict = {
#                 "Submission_Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
#                 "Service_Type": service_type if service_type != "Select service type (optional)" else "",
#                 "Special_Instructions": special_instructions
#             }
            
#             try:
#                 save_to_excel(data_dict, "Service_Information")
#                 st.success("✅ Service Information submitted successfully!")
#                 st.balloons()
#             except Exception as e:
#                 st.error(f"❌ Error saving data: {str(e)}")

# # ==================== SIDEBAR ====================
# st.sidebar.title("📊 Data Summary")

# # Display record counts for each sheet
# sheet_names = ["Pickup_Information", "Delivery_Information", "Items_to_Ship", "Service_Information"]
# for sheet in sheet_names:
#     df = load_existing_data(sheet)
#     if not df.empty:
#         st.sidebar.success(f"{sheet.replace('_', ' ')}: {len(df)} records")
#     else:
#         st.sidebar.info(f"{sheet.replace('_', ' ')}: 0 records")

# st.sidebar.markdown("---")

# # View data buttons
# st.sidebar.markdown("### 📋 View Data")
# for sheet in sheet_names:
#     if st.sidebar.button(f"View {sheet.replace('_', ' ')}"):
#         df = load_existing_data(sheet)
#         if not df.empty:
#             st.sidebar.dataframe(df)
#         else:
#             st.sidebar.warning(f"No data in {sheet.replace('_', ' ')}")

# # Sidebar - Dummy Data for Testing
# st.sidebar.markdown("---")
# st.sidebar.markdown("### 🧪 Test Data")

# with st.sidebar.expander("Pickup Information Test Data"):
#     st.markdown("""
#     - Shipper Business Name: `Acme Manufacturing Inc`
#     - Pickup Address: `1234 Industrial Blvd`
#     - City: `Los Angeles`
#     - State: `CA`
#     - ZIP: `90001`
#     - Pickup Date: `12/15/2024`
#     - Pickup Time: `09:00 AM`
#     - Shipper Name: `John Smith`
#     - Shipper Email: `john.smith@acme.com`
#     - Shipper Phone: `(310) 555-1234`
#     - Pickup Description: `Loading dock available. Please call 30 mins before arrival.`
#     """)

# with st.sidebar.expander("Delivery Information Test Data"):
#     st.markdown("""
#     - Consignee Business Name: `TechCorp Industries`
#     - Delivery Address: `5678 Commerce Drive`
#     - City: `Chicago`
#     - State: `IL`
#     - ZIP: `60601`
#     - Delivery Date: `12/18/2024`
#     - Delivery Time: `02:00 PM`
#     - Receiver Name: `Sarah Johnson`
#     - Receiver Email: `sarah.j@techcorp.com`
#     - Receiver Phone: `(312) 555-5678`
#     - Delivery Description: `Requires lift gate. Deliver to warehouse B.`
#     """)

# with st.sidebar.expander("Items to Ship Test Data"):
#     st.markdown("""
#     - Description: `Industrial machinery parts - CNC components`
#     - PO Number: `PO-2024-1156`
#     - Units: `3`
#     - Unit Type: `Pallet`
#     - Pieces: `3`
#     - Weight: `850.5`
#     - Length: `48`
#     - Width: `40`
#     - Height: `60`
#     - Class: `70`
#     - NMFC: `133580-03`
#     - Check: Fragile, Machinery, Arrange Lift Gate
#     - EPN Numbers: `EPN-7892, EPN-7893, EPN-7894`
#     """)

# with st.sidebar.expander("Service Information Test Data"):
#     st.markdown("""
#     - Service Type: `Standard`
#     - Special Instructions: `Handle with care. Temperature sensitive equipment. Keep dry.`
#     """)
















# import streamlit as st
# import pandas as pd
# import os
# from datetime import datetime, time

# # Page configuration
# st.set_page_config(page_title="MSE Logistics - Request for Freight", layout="wide")

# # Title
# st.title("MSE Logistics - Request for Freight")
# st.markdown("Fill out the form below and we'll provide you with a competitive freight quote")

# # Excel file path
# EXCEL_FILE = "freight_requests.xlsx"

# def load_existing_data():
#     """Load existing data from Excel file if it exists"""
#     if os.path.exists(EXCEL_FILE):
#         return pd.read_excel(EXCEL_FILE)
#     return pd.DataFrame()

# def save_to_excel(data_dict):
#     """Save form data to Excel, creating columns if they don't exist"""
#     # Load existing data
#     existing_df = load_existing_data()
    
#     # Create a new row as DataFrame
#     new_row = pd.DataFrame([data_dict])
    
#     # If file exists, append the new row
#     if not existing_df.empty:
#         # Ensure all columns from new_row exist in existing_df
#         for col in new_row.columns:
#             if col not in existing_df.columns:
#                 existing_df[col] = None
        
#         # Ensure all columns from existing_df exist in new_row
#         for col in existing_df.columns:
#             if col not in new_row.columns:
#                 new_row[col] = None
        
#         # Reorder new_row columns to match existing_df
#         new_row = new_row[existing_df.columns]
        
#         # Concatenate
#         updated_df = pd.concat([existing_df, new_row], ignore_index=True)
#     else:
#         updated_df = new_row
    
#     # Save to Excel
#     updated_df.to_excel(EXCEL_FILE, index=False)
#     return True

# # Initialize session state for items
# if 'items' not in st.session_state:
#     st.session_state.items = [{}]

# # Form
# with st.form("freight_form"):
#     st.header("Pickup Information")
    
#     col1, col2 = st.columns(2)
#     with col1:
#         shipper_business_name = st.text_input("Shipper Business Name*", placeholder="Enter shipper business name")
    
#     pickup_address = st.text_input("Pickup Address*", placeholder="Enter pickup address")
    
#     col1, col2, col3 = st.columns(3)
#     with col1:
#         pickup_city = st.text_input("City*", placeholder="City", key="pickup_city")
#     with col2:
#         pickup_state = st.text_input("State*", placeholder="State", key="pickup_state")
#     with col3:
#         pickup_zip = st.text_input("ZIP Code*", placeholder="ZIP", key="pickup_zip")
    
#     col1, col2 = st.columns(2)
#     with col1:
#         pickup_date = st.date_input("Pickup Date*")
#     with col2:
#         col_time, col_asap = st.columns([3, 1])
#         with col_time:
#             pickup_time = st.time_input("Pickup Time*")
#         with col_asap:
#             pickup_asap = st.checkbox("ASAP", key="pickup_asap")
    
#     col1, col2 = st.columns(2)
#     with col1:
#         shipper_name = st.text_input("Shipper Name*", placeholder="Enter shipper name")
#     with col2:
#         shipper_email = st.text_input("Shipper Email (Optional)", placeholder="Enter shipper email")
    
#     shipper_phone = st.text_input("Shipper Phone*", placeholder="Enter shipper phone")
    
#     pickup_description = st.text_area("Pickup Description (Optional)", 
#                                      placeholder="Any special pickup instructions or notes",
#                                      height=100)
    
#     st.markdown("---")
#     st.header("Delivery Information")
    
#     consignee_business_name = st.text_input("Consignee Business Name*", 
#                                            placeholder="Enter consignee business name")
    
#     delivery_address = st.text_input("Delivery Address*", placeholder="Enter delivery address")
    
#     col1, col2, col3 = st.columns(3)
#     with col1:
#         delivery_city = st.text_input("City*", placeholder="City", key="delivery_city")
#     with col2:
#         delivery_state = st.text_input("State*", placeholder="State", key="delivery_state")
#     with col3:
#         delivery_zip = st.text_input("ZIP Code*", placeholder="ZIP", key="delivery_zip")
    
#     col1, col2 = st.columns(2)
#     with col1:
#         delivery_date = st.date_input("Delivery Date*")
#     with col2:
#         col_time, col_asap = st.columns([3, 1])
#         with col_time:
#             delivery_time = st.time_input("Delivery Time*")
#         with col_asap:
#             delivery_asap = st.checkbox("ASAP", key="delivery_asap")
    
#     col1, col2 = st.columns(2)
#     with col1:
#         receiver_name = st.text_input("Receiver Name*", placeholder="Enter receiver name")
#     with col2:
#         receiver_email = st.text_input("Receiver Email (Optional)", placeholder="Enter receiver email")
    
#     receiver_phone = st.text_input("Receiver Phone*", placeholder="Enter receiver phone")
    
#     delivery_description = st.text_area("Delivery Description (Optional)", 
#                                        placeholder="Any special delivery instructions or notes",
#                                        height=100)
    
#     st.markdown("---")
#     st.header("Items to Ship")
    
#     # Item 1 fields
#     st.subheader("Item 1")
    
#     item_description = st.text_area("Description*", placeholder="Describe the item", 
#                                    height=100, key="item_desc_1")
    
#     item_po_number = st.text_input("PO Number#", placeholder="Enter PO Number", key="item_po_1")
    
#     col1, col2, col3, col4 = st.columns(4)
#     with col1:
#         item_units = st.text_input("Units*", placeholder="Enter units", key="item_units_1")
#     with col2:
#         item_unit_type = st.selectbox("Unit Type*", 
#                                      ["Select Type", "Pallet", "Box", "Crate", "Container"],
#                                      key="item_type_1")
#     with col3:
#         item_pieces = st.number_input("Pieces*", min_value=1, value=1, key="item_pieces_1")
#     with col4:
#         item_weight = st.number_input("Weight (lbs)*", min_value=0.0, step=0.1, key="item_weight_1")
    
#     col1, col2, col3, col4 = st.columns(4)
#     with col1:
#         item_length = st.number_input("Length (in)*", min_value=0.0, step=0.1, key="item_length_1")
#     with col2:
#         item_width = st.number_input("Width (in)*", min_value=0.0, step=0.1, key="item_width_1")
#     with col3:
#         item_height = st.number_input("Height (in)*", min_value=0.0, step=0.1, key="item_height_1")
#     with col4:
#         item_class = st.selectbox("Class (Optional)", 
#                                  ["Select class", "50", "55", "60", "65", "70", "77.5", "85", "92.5", "100", "110", "125", "150", "175", "200", "250", "300", "400", "500"],
#                                  key="item_class_1")
    
#     item_nmfc = st.text_input("NMFC (Optional)", placeholder="NMFC (Optional)", key="item_nmfc_1")
    
#     st.markdown("**Handling Unit**")
#     col1, col2, col3, col4, col5, col6 = st.columns(6)
#     with col1:
#         item_fragile = st.checkbox("Fragile", key="item_fragile_1")
#     with col2:
#         item_hazmat = st.checkbox("Hazmat", key="item_hazmat_1")
#     with col3:
#         item_used = st.checkbox("Used", key="item_used_1")
#     with col4:
#         item_machinery = st.checkbox("Machinery", key="item_machinery_1")
#     with col5:
#         item_lift_gate = st.checkbox("Arrange Lift Gate", key="item_lift_gate_1")
#     with col6:
#         item_fork_lift = st.checkbox("Arrange Fork Lift", key="item_fork_lift_1")
    
#     item_epn = st.text_area("EPN Numbers# (Optional)", 
#                            placeholder="Please enter relevant EPNs for these",
#                            height=80, key="item_epn_1")
    
#     st.markdown("---")
#     st.header("Service Information (Optional)")
    
#     service_type = st.selectbox("Service Type (Optional)", 
#                                ["Select service type (optional)", "Standard", "Express", "Overnight", "Economy"])
    
#     special_instructions = st.text_area("Special Instructions (Optional)", 
#                                        placeholder="Any special handling requirements or delivery instructions",
#                                        height=100)
    
#     # Submit button
#     submitted = st.form_submit_button("Submit", use_container_width=True)
    
#     if submitted:
#         # Validate required fields
#         required_fields = [
#             shipper_business_name, pickup_address, pickup_city, pickup_state, pickup_zip,
#             shipper_name, shipper_phone, consignee_business_name, delivery_address,
#             delivery_city, delivery_state, delivery_zip, receiver_name, receiver_phone,
#             item_description, item_units, item_pieces, item_weight, item_length, 
#             item_width, item_height
#         ]
        
#         if not all(required_fields) or item_unit_type == "Select Type":
#             st.error("Please fill in all required fields marked with *")
#         else:
#             # Prepare data dictionary
#             data_dict = {
#                 # Timestamp
#                 "Submission_Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                
#                 # Pickup Information
#                 "Shipper_Business_Name": shipper_business_name,
#                 "Pickup_Address": pickup_address,
#                 "Pickup_City": pickup_city,
#                 "Pickup_State": pickup_state,
#                 "Pickup_ZIP": pickup_zip,
#                 "Pickup_Date": pickup_date.strftime("%Y-%m-%d"),
#                 "Pickup_Time": pickup_time.strftime("%H:%M"),
#                 "Pickup_ASAP": "Yes" if pickup_asap else "No",
#                 "Shipper_Name": shipper_name,
#                 "Shipper_Email": shipper_email,
#                 "Shipper_Phone": shipper_phone,
#                 "Pickup_Description": pickup_description,
                
#                 # Delivery Information
#                 "Consignee_Business_Name": consignee_business_name,
#                 "Delivery_Address": delivery_address,
#                 "Delivery_City": delivery_city,
#                 "Delivery_State": delivery_state,
#                 "Delivery_ZIP": delivery_zip,
#                 "Delivery_Date": delivery_date.strftime("%Y-%m-%d"),
#                 "Delivery_Time": delivery_time.strftime("%H:%M"),
#                 "Delivery_ASAP": "Yes" if delivery_asap else "No",
#                 "Receiver_Name": receiver_name,
#                 "Receiver_Email": receiver_email,
#                 "Receiver_Phone": receiver_phone,
#                 "Delivery_Description": delivery_description,
                
#                 # Item Information
#                 "Item_Description": item_description,
#                 "Item_PO_Number": item_po_number,
#                 "Item_Units": item_units,
#                 "Item_Unit_Type": item_unit_type,
#                 "Item_Pieces": item_pieces,
#                 "Item_Weight_lbs": item_weight,
#                 "Item_Length_in": item_length,
#                 "Item_Width_in": item_width,
#                 "Item_Height_in": item_height,
#                 "Item_Class": item_class if item_class != "Select class" else "",
#                 "Item_NMFC": item_nmfc,
#                 "Item_Fragile": "Yes" if item_fragile else "No",
#                 "Item_Hazmat": "Yes" if item_hazmat else "No",
#                 "Item_Used": "Yes" if item_used else "No",
#                 "Item_Machinery": "Yes" if item_machinery else "No",
#                 "Item_Lift_Gate": "Yes" if item_lift_gate else "No",
#                 "Item_Fork_Lift": "Yes" if item_fork_lift else "No",
#                 "Item_EPN_Numbers": item_epn,
                
#                 # Service Information
#                 "Service_Type": service_type if service_type != "Select service type (optional)" else "",
#                 "Special_Instructions": special_instructions
#             }
            
#             # Save to Excel
#             try:
#                 save_to_excel(data_dict)
#                 st.success("✅ Form submitted successfully! Your freight request has been saved.")
#                 st.balloons()
#             except Exception as e:
#                 st.error(f"❌ Error saving data: {str(e)}")

# # Display existing records count
# if os.path.exists(EXCEL_FILE):
#     df = load_existing_data()
#     st.sidebar.success(f"📊 Total Requests: {len(df)}")
    
#     if st.sidebar.button("View All Requests"):
#         st.sidebar.dataframe(df)






# # Sidebar - Dummy Data for Testing
# st.sidebar.markdown("---")
# st.sidebar.markdown("### 🧪 Test Data")
# if st.sidebar.button("Fill Dummy Data"):
#     st.sidebar.info("Click fields in the form and paste the values shown below")
    
# st.sidebar.markdown("""
# **Pickup Information:**
# - Shipper Business Name: `Acme Manufacturing Inc`
# - Pickup Address: `1234 Industrial Blvd`
# - City: `Los Angeles`
# - State: `CA`
# - ZIP: `90001`
# - Pickup Date: `12/15/2024`
# - Pickup Time: `09:00 AM`
# - Shipper Name: `John Smith`
# - Shipper Email: `john.smith@acme.com`
# - Shipper Phone: `(310) 555-1234`
# - Pickup Description: `Loading dock available. Please call 30 mins before arrival.`

# **Delivery Information:**
# - Consignee Business Name: `TechCorp Industries`
# - Delivery Address: `5678 Commerce Drive`
# - City: `Chicago`
# - State: `IL`
# - ZIP: `60601`
# - Delivery Date: `12/18/2024`
# - Delivery Time: `02:00 PM`
# - Receiver Name: `Sarah Johnson`
# - Receiver Email: `sarah.j@techcorp.com`
# - Receiver Phone: `(312) 555-5678`
# - Delivery Description: `Requires lift gate. Deliver to warehouse B.`

# **Item Information:**
# - Description: `Industrial machinery parts - CNC components`
# - PO Number: `PO-2024-1156`
# - Units: `3`
# - Unit Type: `Pallet`
# - Pieces: `3`
# - Weight: `850.5`
# - Length: `48`
# - Width: `40`
# - Height: `60`
# - Class: `70`
# - NMFC: `133580-03`
# - Check: Fragile, Machinery, Arrange Lift Gate
# - EPN Numbers: `EPN-7892, EPN-7893, EPN-7894`

# **Service Information:**
# - Service Type: `Standard`
# - Special Instructions: `Handle with care. Temperature sensitive equipment. Keep dry.`
# """)







import streamlit as st, pandas as pd, time, requests, os, json
st.set_page_config(page_title='WA Broadcast Pro', page_icon='📣', layout='wide')
st.title('📣 WhatsApp Broadcast Pro (Cloud API)')
with st.sidebar:
    token = st.text_input('Access Token', os.getenv('META_ACCESS_TOKEN',''), type='password')
    phone_id = st.text_input('Phone Number ID', os.getenv('WHATSAPP_PHONE_NUMBER_ID',''))
    tmpl = st.text_input('Template name', 'promo_update')
    lang = st.text_input('Language code', 'en')
    dry = st.checkbox('Dry run (no send)', True)
    tpm = st.slider('Throttle msgs/min', 5, 60, 20)
st.write('CSV: phone,var1,var2,...  (international format without +)')
csv = st.file_uploader('Upload CSV', type=['csv'])
if st.button('🚀 Start Broadcast'):
    if not (token and phone_id and tmpl and lang and csv): st.error('Missing inputs'); st.stop()
    df=pd.read_csv(csv); log=[]; sent=0; errs=0
    for _,row in df.iterrows():
        phone=str(row['phone']).strip().replace('+','')
        params=[{'type':'text','text':str(row[c])} for c in df.columns if str(c).startswith('var')]
        payload={'messaging_product':'whatsapp','to':phone,'type':'template','template':{'name':tmpl,'language':{'code':lang},'components':[{'type':'body','parameters':params}] if params else [{'type':'body','parameters':[]}] } }
        if dry: log.append({'phone':phone,'status':'DRYRUN','payload':payload}); continue
        try:
            r=requests.post(f'https://graph.facebook.com/v19.0/{phone_id}/messages', headers={'Authorization':f'Bearer {token}','Content-Type':'application/json'}, json=payload, timeout=20)
            if r.status_code==200: sent+=1; log.append({'phone':phone,'status':'sent'})
            else: errs+=1; log.append({'phone':phone,'status':f'error {r.status_code} {r.text}'})
        except Exception as e: errs+=1; log.append({'phone':phone,'status':f'error {e}'})
        time.sleep(60.0/max(1,tpm))
    st.success(f'Done. Sent:{sent} Errors:{errs} Total:{len(df)}')
    st.download_button('⬇️ Download log.json', json.dumps(log, indent=2).encode('utf-8'), 'broadcast_log.json','application/json')

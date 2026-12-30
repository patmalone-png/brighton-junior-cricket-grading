import io
import json
import pandas as pd
import streamlit as st
from extractor import DEFAULT_URL, capture, parse

st.set_page_config(page_title='Brighton PlayHQ extraction test', layout='wide')
st.title('Brighton Junior Cricket | PlayHQ extraction test')
st.caption('Proof of concept only. Reads public match pages; does not access hidden player records.')
url = st.text_input('Public PlayHQ Game Centre URL', DEFAULT_URL)
if st.button('Test extraction', type='primary'):
    try:
        with st.spinner('Opening the match in Chromium and reading Scorecard / Line-up...'):
            result = capture(url)
            rows = parse(result)
        st.session_state['result'] = result
        st.session_state['rows'] = rows
    except Exception as exc:
        st.error(f'Extraction failed: {exc}')
if 'result' in st.session_state:
    result = st.session_state['result']
    rows = st.session_state['rows']
    st.subheader('Diagnostic result')
    st.json({k: result[k] for k in ('url','final_url','title','http_status')})
    st.metric('HTML table rows captured', len(rows))
    if rows:
        st.dataframe(pd.DataFrame([{'view': r['view'], 'table': r['table'], 'cells': ' | '.join(r['cells'])} for r in rows]), use_container_width=True)
    else:
        st.warning('No HTML table rows detected. This does not prove the match data is unavailable: PlayHQ may use non-table elements or restrict automated access. Inspect the captured text below.')
    for snap in result['pages']:
        with st.expander(f"Rendered page text: {snap['tab']}"):
            st.text_area('Page text', snap['text'][:50000], height=320, key=snap['tab'])
    payload = {'metadata': {k: result[k] for k in ('url','final_url','title','http_status')}, 'rows': rows, 'page_text': [{'view': p['tab'], 'text': p['text']} for p in result['pages']]}
    st.download_button('Download diagnostic JSON', json.dumps(payload, ensure_ascii=False, indent=2).encode(), file_name='playhq_diagnostic.json', mime='application/json')
    if rows:
        frame = pd.DataFrame([{'view': r['view'], 'table': r['table'], 'cells': ' | '.join(r['cells'])} for r in rows])
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine='openpyxl') as writer:
            frame.to_excel(writer, index=False, sheet_name='Extracted rows')
        st.download_button('Download extracted rows (Excel)', buf.getvalue(), file_name='playhq_extracted_rows.xlsx', mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
st.info('Do not upload diagnostic files publicly: they may contain names of junior players.')

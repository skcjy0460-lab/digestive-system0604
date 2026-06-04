import streamlit as st
import json

# 페이지 설정
st.set_page_config(page_title="소화기용제 처방 가이드 (HIRA 기준)", layout="wide")

# 데이터 로드
def load_data():
    with open('medicine_db.json', 'r', encoding='utf-8') as f:
        return json.load(f)

db = load_data()

# 사이드바: 약제 분류 정보
st.sidebar.title("📚 약제 분류 정보")
for cat, info in db['categories'].items():
    with st.sidebar.expander(cat):
        if 'subcategories' in info:
            for sub, items in info['subcategories'].items():
                st.write(f"**{sub}**")
                st.write(", ".join(items))
        else:
            st.write(", ".join(info['items']))
        st.caption(f"💡 기준: {info['rule']}")

# 메인 화면
st.title("🏥 소화기용제 처방 가이드 및 조합 체크")
st.markdown("""
본 프로그램은 **건강보험심사평가원(HIRA)**의 심사지침을 기반으로 제작되었습니다.  
원무 및 청구심사 업무 시 소화기용제 병용 처방의 적절성을 빠르게 확인하고 실수를 방지하는 데 목적이 있습니다.
""")

# 처방 조합 체크 섹션
st.header("🔍 처방 조합 체크")
col1, col2 = st.columns(2)

with col1:
    st.subheader("약제 선택")
    
    selected_attack = st.multiselect("1. 공격인자억제제 (PPI, H2RA, P-CAB)", 
                                     db['categories']['공격인자억제제']['subcategories']['PPI'] + 
                                     db['categories']['공격인자억제제']['subcategories']['H2RA'] + 
                                     db['categories']['공격인자억제제']['subcategories']['P-CAB'])
    
    selected_defense = st.multiselect("2. 방어인자증강제 (위점막보호제 등)", 
                                      db['categories']['방어인자증강제']['items'])
    
    selected_symptom = st.multiselect("3. 증상개선제 (위장관운동조절제)", 
                                      db['categories']['증상개선제']['items'])
    
    selected_antacid = st.multiselect("4. 제산제", 
                                      db['categories']['제산제']['items'])

with col2:
    st.subheader("체크 결과")
    
    # 로직 체크
    warnings = []
    success = []
    
    # 1. 공격인자억제제 중복 체크
    attack_count = len(selected_attack)
    if attack_count > 1:
        # PPI + H2RA 예외 케이스 확인
        is_ppi = any("PPI" in str(item) or any(p in item for p in ["Esomeprazole", "Omeprazole", "Lansoprazole", "Pantoprazole", "Rabeprazole", "Dexlansoprazole", "Ilaprazole"]) for item in selected_attack)
        is_h2ra = any("H2RA" in str(item) or any(h in item for h in ["Famotidine", "Nizatidine", "Cimetidine", "Lafutidine", "Roxatidine"]) for item in selected_attack)
        
        if attack_count == 2 and is_ppi and is_h2ra:
            warnings.append("⚠️ **주의 (PPI + H2RA):** 원칙적으로 1종만 인정되나, 야간 산 과다분비 증상이 객관적으로 확인되는 경우 PPI(주간) + H2RA(취침전) 병용이 인정될 수 있습니다. 소견서 작성을 권장합니다.")
        else:
            warnings.append("❌ **삭감 위험 (공격인자억제제 중복):** 동일 계열 내 2종 이상 처방되었습니다. 1종만 급여 인정됩니다.")
    elif attack_count == 1:
        success.append("✅ 공격인자억제제 1종 선택됨")

    # 2. 방어인자증강제 중복 체크
    if len(selected_defense) > 1:
        warnings.append("❌ **삭감 위험 (방어인자증강제 중복):** 방어인자증강제는 1종만 급여 인정됩니다.")
    elif len(selected_defense) == 1:
        success.append("✅ 방어인자증강제 1종 선택됨")

    # 3. 증상개선제 중복 체크
    if len(selected_symptom) > 1:
        warnings.append("❌ **삭감 위험 (증상개선제 중복):** 증상개선제는 1종만 급여 인정됩니다.")
    elif len(selected_symptom) == 1:
        success.append("✅ 증상개선제 1종 선택됨")

    # 4. 제산제 체크
    if len(selected_antacid) >= 1:
        success.append("✅ 제산제 선택됨 (타 계열과 병용 가능)")

    # 결과 표시
    if not (selected_attack or selected_defense or selected_symptom or selected_antacid):
        st.info("처방할 약제를 선택해 주세요.")
    else:
        for msg in warnings:
            st.error(msg)
        for msg in success:
            st.success(msg)
            
        if not warnings and (selected_attack or selected_defense or selected_symptom):
            st.balloons()
            st.info("✅ 현재 조합은 심사 기준상 적절한 것으로 판단됩니다.")

# 상세 가이드 섹션
st.divider()
st.header("📋 실무 활용 가이드")

tab1, tab2, tab3 = st.tabs(["처방 순서 및 전략", "가능/불가능 조합 예시", "심사 청구 팁"])

with tab1:
    st.write("""
    1. **주 치료제 선정:** 환자의 증상(속쓰림, 통증 등)에 따라 PPI, P-CAB 또는 H2RA 중 하나를 선택합니다.
    2. **보조제 추가:** 점막 보호가 필요한 경우 방어인자증강제를, 소화불량이나 팽만감이 동반된 경우 증상개선제를 추가합니다.
    3. **증상 조절:** 즉각적인 산 중화가 필요한 경우 제산제를 추가할 수 있습니다.
    4. **조합 한도:** 원칙적으로 [공격1 + 방어1 + 증상1 + 제산제] 조합이 가장 안전한 최대 조합입니다.
    """)

with tab2:
    col_a, col_b = st.columns(2)
    with col_a:
        st.success("**✅ 가능 조합 (예시)**")
        st.write("- 케이캡(공격) + 무코스타(방어) + 가스모틴(증상)")
        st.write("- 넥시움(공격) + 스티렌(방어) + 알마겔(제산)")
        st.write("- 가스터(공격) + 가나톤(증상) + 겔포스(제산)")
    with col_b:
        st.error("**❌ 불가능/삭감 조합 (예시)**")
        st.write("- 넥시움(PPI) + 케이캡(P-CAB) : 중복 공격인자억제")
        st.write("- 무코스타(방어) + 스티렌(방어) : 중복 방어인자증강")
        st.write("- 가스모틴(증상) + 가나톤(증상) : 중복 증상개선")

with tab3:
    st.warning("⚠️ **심사 청구 시 유의사항**")
    st.write("""
    - **상병명 일치:** 약제의 허가사항(위궤양, 역류성식도염 등)과 청구 상병명이 반드시 일치해야 합니다.
    - **병용 사유 기재:** PPI와 H2RA 병용 등 예외적인 경우, 진료기록부에 야간 증상에 대한 기록을 상세히 남기고 청구 시 특정내역(JX999 등)에 기재하는 것이 안전합니다.
    - **장기 처방:** 소화기용제의 장기 처방 시 급여 인정 기간을 확인하세요.
    """)

# 푸터
st.divider()
st.caption("© 2026 병원 경영 컨설팅 도구 - HIRA 기준 기반 소화기용제 가이드 v1.0")

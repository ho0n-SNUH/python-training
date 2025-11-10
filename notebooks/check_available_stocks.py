#!/usr/bin/env python3
"""
IEX Cloud API를 통해 사용 가능한 주식 심볼 목록을 확인하는 스크립트

사용법:
    python check_available_stocks.py
"""

import pyEX as p
import pandas as pd

# IEX Cloud API 클라이언트 초기화
c = p.Client(api_token="pk_353fe2ce67cd4c16b30a748ff783c865", version="v1")

def get_all_symbols():
    """
    IEX Cloud에서 사용 가능한 모든 심볼 가져오기

    Returns:
        DataFrame: 심볼, 회사명, 거래소, 유형 등의 정보
    """
    try:
        symbols = c.symbols()
        df = pd.DataFrame(symbols)
        return df
    except Exception as e:
        print(f"Error fetching symbols: {e}")
        return None

def filter_common_stocks(df):
    """
    보통주(Common Stock)만 필터링

    Args:
        df: 전체 심볼 DataFrame

    Returns:
        DataFrame: 보통주만 포함
    """
    if df is not None and 'type' in df.columns:
        return df[df['type'] == 'cs']
    return df

def search_by_keyword(df, keyword):
    """
    키워드로 기업 검색

    Args:
        df: 심볼 DataFrame
        keyword: 검색 키워드 (회사명 또는 심볼)

    Returns:
        DataFrame: 검색 결과
    """
    if df is None:
        return None

    keyword = keyword.upper()
    mask = (df['symbol'].str.contains(keyword, na=False)) | \
           (df['name'].str.upper().str.contains(keyword, na=False))
    return df[mask]

def get_major_companies():
    """
    주요 기업들의 심볼 목록 반환

    Returns:
        list: 주요 기업 티커 리스트
    """
    return [
        # 기술
        "AAPL",  # Apple
        "MSFT",  # Microsoft
        "GOOGL", # Alphabet (Google)
        "AMZN",  # Amazon
        "META",  # Meta (Facebook)
        "NVDA",  # NVIDIA
        "TSLA",  # Tesla

        # 금융
        "JPM",   # JPMorgan Chase
        "BAC",   # Bank of America
        "WFC",   # Wells Fargo
        "GS",    # Goldman Sachs
        "MS",    # Morgan Stanley

        # 소비재
        "WMT",   # Walmart
        "HD",    # Home Depot
        "NKE",   # Nike
        "MCD",   # McDonald's

        # 헬스케어
        "JNJ",   # Johnson & Johnson
        "PFE",   # Pfizer
        "UNH",   # UnitedHealth

        # 에너지
        "XOM",   # Exxon Mobil
        "CVX",   # Chevron
    ]

def check_ticker_availability(ticker):
    """
    특정 티커의 데이터 사용 가능 여부 확인

    Args:
        ticker: 주식 심볼

    Returns:
        dict: 사용 가능한 데이터 종류
    """
    results = {
        'ticker': ticker.upper(),
        'balance_sheet': False,
        'income_statement': False,
        'cash_flow': False,
        'key_stats': False
    }

    try:
        c.balanceSheetDF(ticker)
        results['balance_sheet'] = True
    except:
        pass

    try:
        c.incomeStatementDF(ticker)
        results['income_statement'] = True
    except:
        pass

    try:
        c.cashFlowDF(ticker)
        results['cash_flow'] = True
    except:
        pass

    try:
        c.keyStats(ticker)
        results['key_stats'] = True
    except:
        pass

    return results

if __name__ == "__main__":
    print("=" * 60)
    print("IEX Cloud API - 사용 가능한 주식 확인")
    print("=" * 60)

    # 1. 전체 심볼 목록 가져오기
    print("\n1. 전체 심볼 목록 가져오는 중...")
    all_symbols = get_all_symbols()

    if all_symbols is not None:
        print(f"✓ 총 {len(all_symbols)} 개의 심볼 발견")

        # 2. 보통주만 필터링
        common_stocks = filter_common_stocks(all_symbols)
        if common_stocks is not None:
            print(f"✓ 보통주: {len(common_stocks)} 개")

        # 3. 주요 거래소별 통계
        if 'exchange' in all_symbols.columns:
            print("\n2. 거래소별 분포:")
            print(all_symbols['exchange'].value_counts().head(10))

        # 4. 샘플 기업 표시
        print("\n3. 샘플 기업 (상위 20개):")
        display_cols = ['symbol', 'name', 'exchange', 'type']
        available_cols = [col for col in display_cols if col in all_symbols.columns]
        print(all_symbols[available_cols].head(20).to_string(index=False))

    # 5. 주요 기업 목록
    print("\n" + "=" * 60)
    print("4. 주요 기업 목록 (데이터 사용 가능 확인)")
    print("=" * 60)

    major = get_major_companies()
    print(f"\n검사 중: {len(major)}개 기업...\n")

    available = []
    for ticker in major[:5]:  # 처음 5개만 테스트 (API 제한 고려)
        result = check_ticker_availability(ticker)
        status = "✓" if all([result['balance_sheet'], result['income_statement'],
                             result['key_stats']]) else "✗"
        available.append(result)
        print(f"{status} {ticker:6s} - BS:{result['balance_sheet']} IS:{result['income_statement']} KS:{result['key_stats']}")

    # 6. 검색 예시
    print("\n" + "=" * 60)
    print("5. 검색 기능 테스트")
    print("=" * 60)

    if all_symbols is not None:
        search_terms = ["TESLA", "APPLE", "BANK"]
        for term in search_terms:
            results = search_by_keyword(all_symbols, term)
            if results is not None and len(results) > 0:
                print(f"\n'{term}' 검색 결과: {len(results)}개")
                print(results[available_cols].head(3).to_string(index=False))

    print("\n" + "=" * 60)
    print("✓ 완료!")
    print("=" * 60)

"""Altre voci dei bilanci al loro giorno di deposito, dagli stessi archivi trimestrali della SEC di `scarica_conti.py` (stesse colonne, stesse regole: solo il
consolidato, niente dopo il 31/12/2024). Serve alle prove 273 e 274 e a quelle che verranno: un solo scarico per tutte.
Uso: python3 -m stock.ricerca.scarica_conti_voci [2012q1 2024q4]. Scrive ricerca/dati/conti_voci/AAAAqN.parquet; le voci di `VOCI` di `scarica_conti.py` restano in dati/conti/."""
import sys, time
from stock.ricerca import scarica_conti as S

VOCI = {
    # soldi incassati dai clienti e non ancora contati come ricavo
    "ContractWithCustomerLiability", "ContractWithCustomerLiabilityCurrent", "ContractWithCustomerLiabilityNoncurrent",
    "DeferredRevenue", "DeferredRevenueCurrent", "DeferredRevenueNoncurrent", "DeferredRevenueCurrentAndNoncurrent",
    "DeferredRevenueAndCreditsCurrent", "DeferredRevenueAndCreditsNoncurrent", "CustomerDepositsCurrent", "CustomerAdvancesCurrent",
    # spesa di ricerca, vendita e gestione
    "ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost", "ResearchAndDevelopmentExpenseSoftwareExcludingAcquiredInProcessCost",
    "ResearchAndDevelopmentInProcess", "SellingGeneralAndAdministrativeExpense", "SellingAndMarketingExpense", "GeneralAndAdministrativeExpense", "AdvertisingExpense",
    # il resto dello stato patrimoniale e della cassa
    "AssetsCurrent", "Liabilities", "LiabilitiesCurrent", "CashAndCashEquivalentsAtCarryingValue", "ShortTermInvestments", "AccountsReceivableNetCurrent", "InventoryNet",
    "AccountsPayableCurrent", "PropertyPlantAndEquipmentNet", "Goodwill", "LongTermDebt", "LongTermDebtNoncurrent", "LongTermDebtCurrent", "DebtCurrent",
    "OperatingIncomeLoss", "InterestExpense", "IncomeTaxExpenseBenefit", "DepreciationDepletionAndAmortization", "ShareBasedCompensation",
    "PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsForRepurchaseOfCommonStock", "PaymentsOfDividendsCommonStock", "PaymentsOfDividends", "ProceedsFromIssuanceOfCommonStock",
}

if __name__ == "__main__":
    S.D = S.D.with_name("conti_voci"); S.VOCI = VOCI; S.D.mkdir(parents=True, exist_ok=True)
    da, a = sys.argv[1:3] if len(sys.argv) > 2 else ("2012q1", "2024q4")
    for t in S.trimestri(da, a):
        e = S.uno(t)
        if e:
            print(t, "righe", e[0], "societa'", e[1], "MB", e[2], flush=True); time.sleep(2)
    print("FINITO", da, a, len(list(S.D.glob("*.parquet"))), "trimestri", flush=True)

from src.manager import Manager
from src.models import ApartmentSettlement, Bill, Parameters, TenantSettlement
import pytest

def test_get_apartment_costs_scenarios():
    parameters = Parameters()
    manager = Manager(parameters=parameters)


    assert manager.get_apartment_costs("Apart-nie-istniejacy", 2025,1) == None
    
    assert manager.get_apartment_costs("apart-polanka",1000,2) == 0.0

    assert manager.get_apartment_costs("apart-polanka",2025,1) == 910.0

def test_apartment_costs_with_optional_parameters():
    manager = Manager(Parameters())
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2025-03-15',
        settlement_year=2025,
        settlement_month=2,
        amount_pln=1250.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-03-15',
        settlement_year=2024,
        settlement_month=2,
        amount_pln=1150.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-02-02',
        settlement_year=2024,
        settlement_month=1,
        amount_pln=222.0,
        type='electricity'
    ))

    costs = manager.get_apartment_costs('apartment-1', 2024, 1)
    assert costs is None

    costs = manager.get_apartment_costs('apart-polanka', 2024, 3)
    assert costs == 0.0

    costs = manager.get_apartment_costs('apart-polanka', 2024, 1)
    assert costs == 222.0

    costs = manager.get_apartment_costs('apart-polanka', 2025, 1)
    assert costs == 910.0
    
    costs = manager.get_apartment_costs('apart-polanka', 2024)
    assert costs == 1372.0

    costs = manager.get_apartment_costs('apart-polanka')
    assert costs == 3532.0

def test_create_apartment_settlement():
    parameters = Parameters()
    manager = Manager(parameters)

    settlement_01 = manager.create_apartment_settlement("apart-polanka",2025,1)
    assert isinstance(settlement_01, ApartmentSettlement)
    assert settlement_01.apartment == "apart-polanka"
    assert settlement_01.year == 2025
    assert settlement_01.month == 1
    assert settlement_01.total_rent_pln == 0.0
    assert settlement_01.total_bills_pln == 910.0
    assert settlement_01.total_due_pln == -910.0

    settlement_02 = manager.create_apartment_settlement("apart-polanka",2025,2)
    assert isinstance(settlement_02, ApartmentSettlement)
    assert settlement_02.apartment == "apart-polanka"
    assert settlement_02.year == 2025
    assert settlement_02.month == 2
    assert settlement_02.total_rent_pln == 0.0
    assert settlement_02.total_bills_pln == 0.0
    assert settlement_02.total_due_pln == 0.0

    manager.bills.append(
        Bill(
            apartment="apart-polanka",
            date_due="2025-03-10",
            settlement_year=2025,
            settlement_month=2,
            amount_pln=300.0,
            type="water",
        )
    )

    settlement_02_updated = manager.create_apartment_settlement("apart-polanka",2025,2)
    assert settlement_02_updated.total_bills_pln == 300.0
    assert settlement_02_updated.total_due_pln == -300.0

def test_create_tenant_settlement():
    parameters = Parameters()
    manager = Manager(parameters)

    apt_settlement = manager.create_apartment_settlement("apart-polanka",2025,1)
    assert apt_settlement is not None

    tenant_settlements = manager.create_tenant_settlements(apt_settlement)
    assert isinstance(tenant_settlements, list)
    assert len(tenant_settlements) == 3

    expected = 910.0 / 3
    for ts in tenant_settlements:
        assert isinstance(ts,TenantSettlement)
        assert ts.apartment_settlement == "apart-polanka"
        assert ts.year == 2025
        assert ts.month == 1
        assert ts.bills_pln == pytest.approx(expected)
        assert ts.total_due_pln == pytest.approx(ts.rent_pln + ts.bills_pln)

    settlement_by_tenant = {ts.tenant: ts for ts in tenant_settlements}
    assert set(settlement_by_tenant.keys()) == {"tenant-1", "tenant-2", "tenant-3"}
    assert settlement_by_tenant["tenant-1"].rent_pln == 1500.0
    assert settlement_by_tenant["tenant-2"].rent_pln == 1400.0
    assert settlement_by_tenant["tenant-3"].rent_pln == 1300.0

    manager.tenants = {"tenant-1": manager.tenants["tenant-1"]}
    single_tenant_settlements = manager.create_tenant_settlements(apt_settlement)
    assert len(single_tenant_settlements) == 1
    assert single_tenant_settlements[0].tenant == "tenant-1"
    assert single_tenant_settlements[0].bills_pln == 910.0
    assert single_tenant_settlements[0].total_due_pln == 1500.0 + 910.0

    manager.tenants = {}
    empty_settlements = manager.create_tenant_settlements(apt_settlement)
    assert isinstance(empty_settlements, list)
    assert len(empty_settlements) == 0
    assert empty_settlements == []


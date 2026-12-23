from streamlit.testing.v1 import AppTest

def test_marketplace():
    a = AppTest.from_file("app.py",default_timeout=15).run()
    def page(p):
        a.radio[0].set_value(p).run()
        assert not a.exception
    def role(r):
        a.selectbox[0].select(r).run()
        assert not a.exception
    def click(key):
        a.button(key=key).click().run()
        assert not a.exception
    page("Funding Marketplace")
    assert not a.button
    role("Funder")
    assert len(a.number_input)==2
    a.number_input[0].set_value(495000).run()
    assert a.button(key="send_INV-1001").disabled
    a.number_input[0].set_value(470000).run()
    assert a.metric[2].value=="Rs. 25,000"
    click("send_INV-1001")
    assert len(a.number_input)==1
    click("send_INV-1004")
    assert not a.number_input
    role("Supplier / SME")
    page("My Invoices")
    click("decline_2")
    click("accept_1")
    assert len(a.session_state["transactions"])==2
    assert a.session_state["transactions"][-1]["Amount (PKR)"]==470000
    page("Transactions")
    assert len(a.dataframe[0].value)==2
    page("Submit Invoice")
    a.text_input[0].input("TEST")
    a.text_input[1].input("Buyer")
    a.button[0].click().run()
    page("My Invoices")
    next(b for b in a.button if "TEST" in b.label).click().run()
    role("Funder")
    page("Funding Marketplace")
    assert len(a.number_input)==2
    click("send_TEST")
    click("send_INV-1004")
    assert len(a.session_state["offers"])==4
    assert not a.number_input
    page("Dashboard")
    page("About")

if __name__=="__main__":
    test_marketplace()
    print("Passed")

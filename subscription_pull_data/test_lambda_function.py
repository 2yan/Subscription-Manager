from utils import TableauSession
from get_credentials import get_tableau_creds

session = TableauSession()


def test_tableau_creds():

    creds = get_tableau_creds()
    assert type(creds) == dict
    assert "server" in creds.keys()
    assert "username" in creds.keys()
    assert "password" in creds.keys()


def test_tableau_session():

    assert type(session.token) == str
    assert type(session.site_id) == str
    assert type(session.user_id) == str


def test_server_groups():

    server_groups = session.get_server_groups()
    assert type(server_groups) == list
    assert len(server_groups) > 0


def test_schedules():

    schedules = session.get_schedules()
    assert type(schedules) == list
    assert len(schedules) > 0


def test_sites():

    sites = session.get_schedules()
    assert type(sites) == list
    assert len(sites) > 0


def test_subscription_names():

    subscriptions = session.get_server_subscriptions_names(testing=True)
    assert type(subscriptions) == list
    assert len(subscriptions) > 0


def test_server_views():

    views = session.get_server_views(testing=True)
    assert type(views) == list
    assert len(views) > 0


def test_server_workbooks():

    workbooks = session.get_server_workbooks(testing=True)
    assert type(workbooks) == list
    assert len(workbooks) > 0


def test_site_users():

    users = session.get_site_users(testing=True)
    assert type(users) == list
    assert len(users) > 0


def test_sign_out():

    assert session.sign_out() == "Signed out of Tableau server"

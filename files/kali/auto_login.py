import time
import os 
os.environ["MON_REMOTE_ALLOW_SYSTEM_ACCESS"] = "1"
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By 
from selenium.common.exceptions import  WebDriverException

LOGIN_PAGE = "http://ospos.suaseclab.de/login"
HOME_PAGE = "http://ospos.suaseclab.de/home"
USERNAME = "admin"
PASSWORD = "pointofsale"
SESSION_TIME = 20 

ADD_LOGIN_JS = """ const Cc = Components.classes;

const Ci = Components.interfaces;
let login = Cc["@mozilla.org/login-manager/loginINInfo;1"].createInstance(Ci.nsILoginInfo);
login.init(arguments[0], arguments[0], null, arguments[1], arguments[2], "username", "password");
let callback = arguments[arguments.length -1];
services.logins.assLoginAsync(login).then(()=> callback(true)).catch((e) => callback(String(e)));"""

REMOVE_LOGINS_JS = """ Services.logins.removeAllLogins();"""

#-phase one - Hidden login using headlessly-

hidden_options = Options()
hidden_options.add_argument("-headless")

hidden_browser = webdriver.Firefox(options=hidden_options)
hidden_browser.get(LOGIN_PAGE)
hidden_browser.find_element(By.NAME, "username").send_keys(USERNAME)
hidden_browser.find_element(By.NAME, "password").send_keys(PASSWORD)
hidden_browser.find_element(By.NAME, "loginbutton").click()
time.sleep(2)
Cookies = hidden_browser.get_cookies()
hidden_browser.quit()

if not Cookies :
    raise RuntimeError("login produces no cookies check password ")

#-phase two = visible auto loging -

browser_options = Options()
driver = webdriver.Firefox(options=browser_options)
driver.command_executor._commands["SET_CONTEXT"]=("POST","/session/$sessionID/moz/context")
driver.execute("SET_CONTEXT",{"context":"CHROME"})
response = driver.execute_async_script(ADD_LOGIN_JS,"http:/ospos.suaseclab.de", USERNAME, PASSWORD)
if response is not True:
    print(f"addLoginAsync failed:{response}")
driver.execute("SET_CONTEXT", {"context":"content"})

driver.get(LOGIN_PAGE)
for cookie in cookies:
    try:
        driver.add_cookie({
            "name":cookie["name"],
            "value":cookie["value"],
            "path":cookie.get("path","/")
        })
    except WebDriverException as e:
        print(f"could not set cookie{cookie['name']!r}: {e}")

driver.get(HOME_PAGE)
print("Student is on home page and and already logged in")
print(f"Credential will be wiped out{SESSION_TIME}minutes")
time.sleep(SESSION_TIME * 60)

try:
    driver.execute("SET_CONTEXT", {"context":"chrome"})
    driver.execute_async_script(REMOVE_LOGINS_JS)
    driver.execute("SET_CONTEXT",{"context":"content"})
except WebDriverException:
    pass
try:
    driver.quit()
    print("session time is expired and credential wiped")
except WebDriverException:
    print("broser is already closed")
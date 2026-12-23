=====================
Setup a Guest Network
=====================
This how to will explain how to setup a guest network using the captive portal.
Guest Networks are widely used to allow guests controlled internet access at
hotels, RV Parks or businesses.

.. image:: images/opnsense_hotspot_controller.png
    :width: 100%

.. Note::
    For the example we expect the GUESTNET interface to be connected with your
    actual guest network switch or access point. This tutorial does not explain
    how to setup a wireless network.

.. admonition:: Security considerations
    :class: attention

    The Captive portal functionality operates entirely on the information
    available in the network. Protocols such as ARP or NDP do not provide any
    inherent proof of ownership. Since the portal has no control over the client,
    it is impossible to cryptographically prove a relationship between identity
    and device. Therefore, to improve security, the layer 2 network(s) attached
    to the portal must be properly isolated on the access point/switch level.

    These features are often called "layer 2 isolation" for access points or
    "port isolation" for switches and prevent direct client-to-client communication.
    These features cannot prevent spoofing, but lower visibility in the network.

    If stronger identity is a requirement, the Captive Portal likely isn't
    for you. Consider using 802.1X network access control backed by a RADIUS/
    policy server instead.

    Note that this is less relevant if you use a layer 3 network such as WireGuard.

----------
Businesses
----------
Businesses usually want to share internet access with their guest and show them
a landing page with a welcome message and some usage guidelines (policy). At the
same time it is important to make sure guests won't be able to access the company's
local network and limit the maximum internet usage.

-------------------
Hotels and RV Parks
-------------------
Hotels and RV parks usually utilize a captive portal to allow guests (paid) access
to internet for a limited duration. Guests need to login using a voucher they can
either buy or obtain for free at the reception. OPNsense has built-in support for
vouchers and can easily create them on the fly. With this example we will show
you how to setup the Guest Network for this purpose and setup a reception account
for creating new vouchers.

-------------
Prerequisites
-------------
We will start configuration with a fresh OPNsense installation.
You will need a system with a minimum of 3 ports (LAN/WAN/GUESTNET) for this tutorial.

------------
Good to know
------------
As the Hotel/RV Parks setup is almost identical to the business setup we will start
with that and after finishing add/change the specifics to match the Hotel Guest setup.

----------------------------
Step 1 - Configure Interface
----------------------------
For the Guest Network we will add a new interface.
Go to :menuselection:`Interfaces --> Assignments` and click **+** to add a new interface.
The new interface will be called **OPT1**. Select its device, select **Enabled** and fill in the following data:

============================== ================= ==============================================
 **Description**                GUESTNET          *A descriptive name for the interface*
 **Block Private networks**     unselected
 **Block bogon networks**       unselected
 **IPv4 Configuration Type**    Static IPv4       *Set a static IPv4 address for the example*
 **IPv6 configuration Type**    None
 **MAC address (spoof)**        (Leave Blank)
 **MTU**                        (Leave Blank)
 **MSS**                        (Leave Blank)
 **Media (speed and duplex)**   Default           *You may also select the speed when known*
 **IPv4 address**               192.168.200.1/24  *We will use this segment for our guests*
 **IPv4 gateway rules**         Default
============================== ================= ==============================================

Press **Save** and then **Apply**.

------------------------------
Step 2 - Configure DHCP Server
------------------------------
Go to :menuselection:`Services --> Dnsmasq DNS & DHCP --> General`. Check
**Enable**, add **GUESTNET** to **Interface** alongside any interfaces already
selected, and check **DHCP register firewall rules**. This example uses Unbound
for DNS, so set the Dnsmasq **Listen port** to ``0`` to run Dnsmasq for DHCP
only. Click **Apply**.

Go to :menuselection:`Services --> Dnsmasq DNS & DHCP --> DHCP ranges`, click
**+**, and enter the following settings. Leave the other range settings at their
defaults.

=================== ===================
**Interface**       GUESTNET
**Start address**   192.168.200.100
**End address**     192.168.200.200
=================== ===================

Click **Save**, then **Apply**. By default, Dnsmasq advertises the GUESTNET
interface address (``192.168.200.1``) as both the gateway and the DNS server.
See :doc:`../dnsmasq` for more DHCP options.

---------------------------
Step 3 - Add Firewall Rules
---------------------------

.. Note::
    Rules to allow DNS and access to the captive portal zone webserver are installed automatically.
    If you are overriding this behavior, install the rules as listed in
    `Captive Portal firewall rules <../captiveportal.html#captive-portal-firewall-rules>`__
    before any other rules.

Go to :menuselection:`Firewall --> Rules` to add a new rule.

Now add the following rules (in order of prevalence):


Block Local Networks
--------------------

============================ ============================ =====================================
 **Action**                   Block                        *Block this traffic*
 **Interface**                GUESTNET                     *The GuestNet Interface*
 **Protocol**                 any
 **Source**                   GUESTNET net
 **Destination**              LAN net
 **Category**                 GuestNet Basic Rules         *Category used for grouping rules*
 **Description**              Block Local Networks
============================ ============================ =====================================

Click **Save**.

============================ ============================ =====================================
 **Action**                   Block                        *Block this traffic*
 **Interface**                GUESTNET                     *The GuestNet Interface*
 **Protocol**                 any
 **Source**                   GUESTNET net
 **Destination**              This Firewall
 **Category**                 GuestNet Basic Rules         *Category used for grouping rules*
 **Description**              Block Firewall Access
============================ ============================ =====================================

Click **Save**.

.. Note::
    These rules are used to block access to our local LAN network and firewall access
    from the Guests. If you have multiple local networks then you need to block
    each of them with multiple rules or use a bigger subnet to cover them  all.


Allow Guest Networks
--------------------

============================ ===================== =====================================
 **Action**                   Pass                  *Allow this traffic*
 **Interface**                GUESTNET              *The GuestNet Interface*
 **Protocol**                 any
 **Source**                   GUESTNET net
 **Destination**              any
 **Destination port range**   any
 **Category**                 GuestNet Basic Rules  *Category used for grouping rules*
 **Description**              Allow Guest Network
============================ ===================== =====================================

Click **Save** and then **Apply changes**

------------------------------
Step 4 - Create Captive Portal
------------------------------
Go to :menuselection:`Services --> Captive Portal --> Administration`

To add a new Zone press the **+** in the lower right corner of the form.

.. Note::
    When using multiple interfaces with the captive portal then each interface can
    have its own zone or multiple interfaces can share a zone.

For the *Business* setup we will start with the following settings:

============================ ================ =========================================
 **Enabled**                  Checked
 **Interfaces**               GUESTNET          *Remove the default and add GUESTNET*
 **Authenticate using**       (blank)           *Remove any default setting*
 **Idle timeout**             0                 *Disable Idle Timeout*
 **Hard timeout**             0                 *No hard timeout*
 **Concurrent user logins**   Unchecked         *A user may only login once*
 **SSL certificate**          none              *Use plain http*
 **Hostname**                 (leave blank)     *Used for redirecting login page*
 **Allowed addresses**        (leave blank)
 **Custom template**          none              *Use default template*
 **Description**              Guest Network     *Choose a description for the zone*
============================ ================ =========================================

**Save** and the **Apply**

------------------------
Step 5 - Create Template
------------------------
The template feature is one of the most powerful features of OPNsense's Captive
Portal solution and it's very easy to work with.

Let's create a custom landing page, to do so click on the tab **Templates** and
click on the download icon in the lower right corner ( |download| ).

.. image:: images/template_download.png

Now download the default template, we will use this to create our own.
Unpack the template zip file, you should have something similar to this:

.. image:: images/template_filelisting.png
    :width: 100%

Most files of the template can be modified, but some are default and may not be
changes. Upon upload any changes to the files listed in **exclude.list** will be
ignored. Currently these include the bootstrap JavaScript and some fonts.

With the captive portal enabled the default screen looks like:

.. image:: images/default_login_no_authenticator.png
    :width: 100%

Let's change this default with a new logo and a welcome message, to this:

.. image:: images/mycompany_login.png

To do so use your favourite editor and open the **index.html** file to make the
changes.

Let's make the following changes to the template:

#. Change the logo to **company-logo.png**
#. Remove the navigation bar on the top
#. Remove the height and width from the **<img>** tag
#. Add a welcome text
#. Make a link to the company website

Find the following part:

.. code-block:: html

  <header class="page-head">
  <nav class="navbar navbar-default" >
      <div class="container-fluid">
          <div class="navbar-header">
              <a class="navbar-brand" href="#">
                  <img class="brand-logo" src="images/default-logo.png" height="30" width="150">
              </a>
          </div>
      </div>
  </nav>
  </header>

And change to:

.. code-block:: html

    <header class="page-head">
        <div align="center">
          <a href="#">
              <img class="brand-logo" src="images/company-logo.png">
          </a>
          <h1>Welcome to My Company Guest Network.</h1>
          <h2>Feel free to use the guest network for professional usage</h2>
          <h3>See our website for more details: <a href="https://www.opnsense.org">My Company</a></h3>
        </div>
    </header>

Copy the company logo to the image directory.
Now zip the template directory and upload the new template by pressing the **+**
on the Template tab.

:download:`Download the example Template (full) <resources/mycompany_cptemplate.zip>`

Enter a **Template Name**, for this example we use **Company**.
Hit Upload ( |upload| )

.. |download| image:: images/btn_download.png
    :width: 30px

.. |upload| image:: images/btn_upload.png

To enable the captive portal on the GUESTNET interface just click on **Apply**.

-------------------------------
Step 6 - Limit Guests Bandwidth
-------------------------------
For our example we will reserve 10 Mbps down and 1 Mbps Up for the Guest Network's
Internet Access. This bandwidth will be shared evenly between connected clients.

.. Note::
      With sharing evenly we mean that if 10 users at the same time try to use
      as much bandwidth as possible then everyone gets 1/10th. So in our example
      that would be 1 Mbps down stream (download). It is also possible to limit
      the traffic per user see also :doc:`shaper`

Go to: :menuselection:`Firewall --> Shaper --> Pipes`.

Create a pipe for the Download by pressing the **+** in the lower right corner of
the form and enter the following details:

====================== ===================
 **Enabled**            Checked
 **bandwidth**          10
 **bandwidth Metric**   Mbit/s
 **mask**               Destination
 **Description**        pipe_10Mbps_down
====================== ===================

Click **Save changes**.
And add another pipe for the upload traffic.

====================== ===================
 **Enabled**            Checked
 **bandwidth**          1
 **bandwidth Metric**   Mbit/s
 **mask**               Destination
 **Description**        pipe_1Mbps_up
====================== ===================

Click on **Save changes**.


Create the traffic shaper rules. Click on the tab **Rules** and press the  **+**
to do so.

First toggle the advanced mode (upper left corner of the form) and then fill in
the following details (leave everything not specified on defaults):

================= ==================================
 **sequence**      (leave on default)
 **interface**     WAN
 **interface 2**   GUESTNET
 **direction**     in
 **target**        pipe_10Mbps_down
 **description**   Limit Guests download to 10 Mbps
================= ==================================

Click **Save changes**.

================= ==================================
 **sequence**      (leave on default)
 **interface**     WAN
 **interface 2**   GUESTNET
 **direction**     out
 **target**        pipe_1Mbps_up
 **description**   Limit Guests upload to 1 Mbps
================= ==================================

Click **Save changes**.

Now click on **Apply** to apply the changes.

-------------------------------
Step 7 - Test Business GuestNet
-------------------------------
Connect your PC or laptop to the Guest Network. Check that the client receives an
IPv4 address from the configured range and uses ``192.168.200.1`` as its
gateway and DNS server. Then open a browser.
Enter an address to browse to and you will be presented with the Login form we
created with the template in the previous step. Click on login and start browsing.

To test your traffic shaper go to a speed test site such as http://www.speedtest.net/
After testing your result should be similar to this (if your internet connection
has sufficient bandwidth).

 .. image:: images/cp-traffic-shaping.png
    :width: 100%

.. Note::
    Keep in mind we have only one connected client in this test, so all reserved
    bandwidth will be available for our client.

-------------------
Royal Hotel Example
-------------------
From this point we will implement the Hotel/RV Park solution. You need to follow
step 1-7 first and choose the template you like to use for your guests.

This example will be for our "Royal Hotel".

---------------------------
Step 8 - Add Voucher Server
---------------------------
Go to :menuselection:`System --> Access --> Servers`, click **Add** (**+**),
and enter the following settings.

======================= =========== =====================================
 **Descriptive name**     Vouchers   *The name for your voucher server*
 **Type**                 Voucher
======================= =========== =====================================

Click on **Save**.

------------------------
Step 9 - Create Vouchers
------------------------
Go to :menuselection:`Services --> Captive Portal --> Vouchers`. Select the
**Vouchers** server from the first list above the table and click
**Create vouchers**. To create ten day passes, use the following settings.

======================== ===================
 **Validity**             1 day
 **Expires in**           never
 **Number of vouchers**   10
 **Groupname**            Wi-Fi day pass
======================== ===================

**Validity** starts at first login and continues to run after logout. If you set
a duration under **Expires in**, the countdown starts when the vouchers are
created, even if they go unused. For usage-based accounting, see
:doc:`accounting`.

Click **Generate** to download ``wi-fi day pass.csv``. The export contains
``username``, ``password``, ``vouchergroup``, ``expirytime``, and
``validity``. The expiry time is a Unix timestamp, with ``0`` for no
deadline, and validity is in seconds.

Keep the CSV to distribute the credentials. The firewall stores password
hashes.

Use the usernames and passwords in the CSV to fill in a template for
professional-looking guest vouchers you can print, like the one below.

.. image:: images/cp_royalhotel_voucher.png
    :width: 100%

--------------------------------
Step 10 - Voucher Authentication
--------------------------------
Go to :menuselection:`Services --> Captive Portal --> Administration`. On the
**Zones** tab, edit the **Guest Network** zone using its pencil icon. In
**Authenticate using**, select **Vouchers**. Click **Save**, then **Apply**.

Connect a client to GUESTNET and open the captive portal. Enter a voucher's
username and password from the CSV to verify that the client can log in and
browse the internet.

--------------
Check Sessions
--------------
Go to :menuselection:`Services --> Captive Portal --> Sessions`. Use the
**All Zones** selector to filter for **Guest Network** and find the voucher
username in the session list. To end an active session, click its trash icon.


--------------------
Check Voucher Status
--------------------
Go to :menuselection:`Services --> Captive Portal --> Vouchers`, select the
**Vouchers** server, and choose **Wi-Fi day pass** from the group list.
Check the **State** column for each voucher.

* **unused** means the voucher is available for its first login.
* **valid** means the voucher has been activated and can still be used.
* **expired** means the voucher's validity period or expiry deadline has passed,
  or an administrator has expired it.

To remove all vouchers in the selected group, click the trash icon next to
the group list. Use **Expire selected vouchers** to revoke individual vouchers
or **Drop expired vouchers** to remove expired entries from the group.

------------------------
Advanced - Session popup
------------------------
Let's create a Session Popup so users can see some details about their session and
Logout. For this feature we will use OPNsense's built-in API calls.

In particular we will use the following API call (for zone id 0):

.. code-block::

  /api/captiveportal/access/status/0/

The response on this API call looks like this (for an active session):

.. code-block:: json

  {"userName":"IgJw@Pqf",
  "macAddress":"10:dd:b1:bc:75:46",
  "acc_session_timeout":14095,
  "authenticated_via":"Vouchers",
  "packets_out":2834,
  "bytes_in":512869,
  "last_accessed":1457527526,
  "zoneid":0,
  "sessionId":"npd5bd6SIVQeMfIbWBdong==","
  startTime":1457526930.1719,
  "bytes_out":1322351,
  "ipAddress":"192.168.200.100",
  "packets_in":3181,
  "clientState":"AUTHORIZED"}

It would go a bit to far to explain standard HTML and JavaScript used for
our simple popup, but a full demo template can be downloaded:

:download:`Download the example Template (with popup) <resources/template_popup.zip>`

The demo includes a new file called **session_popup.html** with all the logic to
show the time left on the voucher and a logout button. As well as a simple update
to our index.html page to call the popup on a successful login. The latter looks
like this (shown with a bit of context):

.. code-block:: javascript

  // redirect on successful login
  if (data['clientState'] == 'AUTHORIZED') {
      window.open("session_popup.html","Session Status & Logout","width=400, height=400");

.. image:: images/captiveportal_popup.png
    :width: 100%

-----------------------------
Advanced - CLI Session Status
-----------------------------
OPNsense has a very powerful CLI that is particularly useful for debugging purposes.
For this example we will use the cli to list the status off all active sessions.

Type the following on the cli prompt to do so (for zone id 0):

.. code-block::

  configctl captiveportal list_clients 0


The output will be something similar to this:

.. image:: images/cli_list_captiveportalsessions.png
    :width: 100%

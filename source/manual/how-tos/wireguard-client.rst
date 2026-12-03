============================
WireGuard Road Warrior Setup
============================

.. contents:: Index

-----------------------------------------
Introduction
-----------------------------------------

WireGuard is a simple, fast VPN protocol using modern `cryptography <https://www.wireguard.com/protocol>`__.
It aims to be faster and less complex than IPsec and more performant than OpenVPN.
Initially released for the Linux kernel, it is now available on multiple platforms.

This how-to describes how to configure a central WireGuard instance (server) on OPNsense.
One or more client peers can then connect to it through a VPN tunnel.

Unless mentioned otherwise, leave configuration options at their defaults.

.. _wireguard-client-step-1:

-----------------------------------------
Step 1 - Configure the WireGuard instance
-----------------------------------------

- Go to :menuselection:`VPN --> WireGuard --> Instances`.
- Click **+** to add a new instance and configure the following settings:

================== ====================================================================================================
**Option**         **Value**
================== ====================================================================================================
**Enabled**        Checked
**Name**           Choose a name, for example ``HomeWireGuard``.
**Public Key**     Initially blank. Click the cogwheel to generate a new key pair.
**Private Key**    Initially blank. Generated together with the public key.
**Listen Port**    ``51820`` or a higher, unique port number.
**MTU**            ``1420`` (default), or ``1412`` for PPPoE. This is 80 bytes less than your WAN MTU.
**Tunnel Address** ``10.10.10.1/24``, for example. See the note below.
**Peers**          Leave empty until the client peer is created in :ref:`Step 2 <wireguard-client-step-2>`.
**Disable Routes** Unchecked
================== ====================================================================================================

.. Note::

    Use CIDR notation for the tunnel address and choose a subnet that does not overlap with other networks in your setup.
    The subnet must be large enough for all client peers that will use the tunnel.

    For IPv4, use a private (RFC1918) address, for example ``10.10.10.1/24``.
    For IPv6, use a unique ULA /64 address or a GUA /64 address from your delegated prefix.
    **Do not use a /32 (IPv4) or /128 (IPv6) tunnel address for the instance.**

.. Note::

    Leave **DNS Server** empty. This field appears when ``advanced mode`` is selected.
    Setting a value here will overwrite the OPNsense DNS configuration.

- Click **Save**
- Edit the instance and copy its public key. You will need it for the client configuration in :ref:`Step 6 <wireguard-client-step-6>`.
- Click **Cancel** to close the configuration.

.. _wireguard-client-step-2:

-----------------------------------------
Step 2 - Configure the client peer
-----------------------------------------

.. Tip::

    Peers can also be created under :menuselection:`VPN --> WireGuard --> Peer generator`.
    If Unbound DNS should serve names to these clients, set the DNS server to the tunnel address, for example ``10.10.10.1``.

- Go to :menuselection:`VPN --> WireGuard --> Peers`.
- Click **+** to add a new peer and configure the following settings:

=============== ====================================================================================================
**Option**      **Value**
=============== ====================================================================================================
**Enabled**     Checked
**Name**        Choose a name, for example ``Phone``.
**Public Key**  Copy the public key from the client. If needed, start with :ref:`Step 6 <wireguard-client-step-6>`
                to generate the client keys.
**Allowed IPs** The unique tunnel IP address of the client, for example ``10.10.10.2/32``. Use a /32 for IPv4 or a
                /128 for IPv6 within the subnet configured on the WireGuard instance.
**Instances**   Select the instance you created earlier
=============== ====================================================================================================

- Click **Save**, then **Apply**.

Repeat :ref:`Step 2 <wireguard-client-step-2>` for each client.

.. _wireguard-client-step-3:

-----------------------------------------
Step 3 - Enable or restart WireGuard
-----------------------------------------

- Enable WireGuard via the checkbox above the Apply button, then click **Apply**.

.. _wireguard-client-step-4:

-----------------------------------------
Step 4 - Assignments and routing
-----------------------------------------

Clients that only access local networks behind OPNsense do not require an assigned interface or a Source NAT rule.
If clients should also access the internet through the tunnel, complete the relevant steps below.

Assigning an interface is recommended because it simplifies firewall rules and IPv4 Source NAT.

.. _wireguard-client-step-4a:

Step 4(a) - Assign an interface to WireGuard (recommended)
----------------------------------------------------------

An assigned interface provides the following benefits:

- It creates an alias for the tunnel subnets that can be used in firewall rules.
- It automatically adds an IPv4 Source NAT rule for access to networks outside the local network.
- It allows separate firewall rules for each WireGuard instance (``wgX`` device).
  Without an assigned interface, rules are configured on the default WireGuard group.

To assign the interface:

- Go to :menuselection:`Interfaces --> Assignments`.
- Click **+** to assign a new device.
- Configure the new assignment as follows:

=============== ====================================================================================================
**Option**      **Value**
=============== ====================================================================================================
**Enabled**     Checked
**Lock**        Checked
**Device**      ``wgX`` (X is your instance number)
**Description** ``HomeWireGuard``
=============== ====================================================================================================

.. Note::

    There is no need to configure IP addresses on the assigned interface.
    The tunnel addresses from the instance configuration are assigned automatically when WireGuard is restarted.

- Click **Save**, then **Apply** on the Assignments page.

.. Tip::

    Gateways can be added to assigned interfaces for load balancing across tunnels or more complex routing setups.
    Go to :menuselection:`System --> Gateways --> Configuration` and add a gateway.
    Edit the WireGuard interface under :menuselection:`Interfaces --> Assignments` and enable **Dynamic gateway policy**.
    These routing scenarios are beyond the scope of this how-to.

.. Tip::

    If Unbound DNS is configured to listen on all interfaces, reload it to include the new WireGuard interface.
    This allows clients to use Unbound DNS through the tunnel.

.. _wireguard-client-step-4b:

Step 4(b) - Create a Source NAT rule
-----------------------------------------

Source NAT is only needed when clients should access networks outside the local networks behind OPNsense.
If an interface was assigned in :ref:`Step 4(a) <wireguard-client-step-4a>`, no additional rule is needed for IPv4.
For IPv6, NAT is only needed when the tunnel uses ULA addresses. GUA addresses do not require NAT.

Skip this step if these conditions do not apply to your setup.

- Go to :menuselection:`Firewall --> NAT --> Source NAT`.
- Select ``Hybrid Source NAT rule generation`` if it is not already selected, then click **Apply**.
- Click **Add** and configure the following settings:

======================== ====================================================================================================
**Option**               **Value**
======================== ====================================================================================================
**Interface**            WAN
**Version**              IPv4 or IPv6, as applicable.
**Protocol**             any
**Source address**       The generated subnet alias for the interface assigned in
                         :ref:`Step 4(a) <wireguard-client-step-4a>`, for example ``HomeWireGuard net``. See the hint below
                         if no interface was assigned.
**Source port**          any
**Destination address**  any
**Destination port**     any
**Translate Source IP**  Interface address (leave empty)
======================== ====================================================================================================

- Click **Save**, then **Apply**.

.. Hint::

    Without an assigned interface, specify the tunnel source addresses or subnets manually, for example ``10.10.10.0/24``.
    To simplify maintenance, create an alias under :menuselection:`Firewall --> Aliases` and use it as the source.

    With only one instance and one peer, the default ``WireGuard net`` alias can be used.
    This is generally not recommended because it can lead to unexpected behavior.

.. _wireguard-client-step-5:

-----------------------------------------
Step 5 - Create firewall rules
-----------------------------------------

Two firewall rules are needed. The WAN rule allows clients to connect to the WireGuard server.
The tunnel rule controls which networks clients can access.

Allow connections to the server
-----------------------------------------

- Go to :menuselection:`Firewall --> Rules`.
- Click **+** and configure the following rule:

========================== ====================================================================================================
**Option**                 **Value**
========================== ====================================================================================================
**Interface**              WAN
**Quick**                  Checked
**Action**                 Pass
**Direction**              In
**Version**                IPv4 or any, depending on how clients connect to the server. This setting is separate from the
                           traffic allowed inside the tunnel.
**Protocol**               UDP
**Source**                 any
**Source Port**            any
**Destination**            WAN address
**Destination Port**       The listen port configured on the instance in :ref:`Step 1 <wireguard-client-step-1>`.
========================== ====================================================================================================

- Click **Save**, then **Apply**.

Allow traffic through the tunnel
-----------------------------------------

- Go to :menuselection:`Firewall --> Rules`.
- Click **+** and configure the following rule:

========================== ====================================================================================================
**Option**                 **Value**
========================== ====================================================================================================
**Interface**              The assigned WireGuard interface, for example ``HomeWireGuard``. See the note below.
**Quick**                  Checked
**Action**                 Pass
**Direction**              In
**TCP/IP Version**         IPv4 or any, as applicable.
**Protocol**               any
**Source**                 The generated subnet alias for the interface assigned in
                           :ref:`Step 4(a) <wireguard-client-step-4a>`, for example ``HomeWireGuard net``. See the note below
                           if no interface was assigned.
**Source Port**            any
**Destination**            The addresses clients should be able to access. Use ``any`` or specific addresses and subnets.
**Destination Port**       any
========================== ====================================================================================================

- Click **Save**, then **Apply**.

.. Note::

    Without an assigned interface, create the tunnel rule on the automatically created ``WireGuard`` group.
    This group appears when the instance is enabled and WireGuard is started.

    Specify the tunnel source addresses or subnets manually, or use an alias created under :menuselection:`Firewall --> Aliases`.
    See the hint in :ref:`Step 4(b) <wireguard-client-step-4b>` for details about source aliases.

.. _wireguard-client-step-5a:

-----------------------------------------
Step 5a - Create normalization rules
-----------------------------------------

Create one normalization rule to clamp the TCP maximum segment size (MSS).
Choose the rule below based on the traffic carried inside the tunnel.

- Go to :menuselection:`Firewall --> Settings --> Normalization`.
- Click **+** to create a rule.

IPv4 only
-----------------------------------------

Use these settings if the tunnel only carries IPv4 traffic:

==================== ====================================================================================================
**Option**           **Value**
==================== ====================================================================================================
**Interface**        WireGuard (Group)
**Direction**        Any
**Protocol**         any
**Source**           any
**Destination**      any
**Destination port** any
**Description**      WireGuard MSS Clamping IPv4
**Max mss**          ``1380`` (default), or ``1372`` for PPPoE. This is 40 bytes less than the WireGuard MTU.
==================== ====================================================================================================

IPv4 and IPv6, or IPv6 only
-----------------------------------------

Use these settings if the tunnel carries IPv6 traffic, with or without IPv4:

==================== ====================================================================================================
**Option**           **Value**
==================== ====================================================================================================
**Interface**        WireGuard (Group)
**Direction**        Any
**Protocol**         any
**Source**           any
**Destination**      any
**Destination port** any
**Description**      WireGuard MSS Clamping IPv6
**Max mss**          ``1360`` (default), or ``1352`` for PPPoE. This is 60 bytes less than the WireGuard MTU.
==================== ====================================================================================================

Click **Save** after configuring the rule for your setup.

.. Tip::

    IPv4 and TCP headers are usually 20 bytes each, for a total of 40 bytes.
    IPv6 headers are 40 bytes, increasing the total to 60 bytes for IPv6 TCP.

.. Note::

    MSS clamping allows TCP traffic to pass through the tunnel without fragmentation.
    Without it, ICMP and UDP may work while some encrypted TCP sessions fail.

.. _wireguard-client-step-6:

-----------------------------------------
Step 6 - Configure the WireGuard client
-----------------------------------------

.. Tip::

    Keys can be generated on a device with the `WireGuard client tools <https://www.wireguard.com/install>`__ installed:

    .. code-block:: sh

        wg genkey | tee private.key | wg pubkey > public.key

    WireGuard apps can also generate a key pair for you.

Client configuration depends on the device and application used.
The required settings are described below. Example client and server configurations are included in the appendix.

Client interface settings
-----------------------------------------

Configure these values in the ``[Interface]`` section:

============== ====================================================================================================
**Option**     **Value**
============== ====================================================================================================
**Address**    The client tunnel addresses specified as Allowed IPs in the OPNsense peer configuration, for example
               ``10.10.10.2/32``.
**PrivateKey** The private key generated on the client. Copy the corresponding public key into the OPNsense peer
               configuration in :ref:`Step 2 <wireguard-client-step-2>`.
**DNS**        The DNS servers the client should use for the tunnel, for example ``10.10.10.1``. See the note
               below.
============== ====================================================================================================

Server peer settings
-----------------------------------------

Configure these values in the ``[Peer]`` section:

============== ====================================================================================================
**Option**     **Value**
============== ====================================================================================================
**PublicKey**  The public key from the OPNsense instance configuration in :ref:`Step 1 <wireguard-client-step-1>`.
**Endpoint**   The public IP address or publicly resolvable domain name of the OPNsense host, followed by the
               listen port configured on the instance.
**AllowedIPs** The destination addresses and subnets to route through the tunnel. To route all traffic through it,
               use ``0.0.0.0/0`` for IPv4 and/or ``::/0`` for IPv6.
============== ====================================================================================================

.. Note::

    If the DNS servers are only reachable through the tunnel, include their addresses in ``AllowedIPs``.
    The same applies if you want DNS traffic to use the tunnel.

-----------------------------------------
Appendix - Example configurations
-----------------------------------------

.. Warning::

    **Do not reuse these example keys!**

An example client configuration file:

.. code-block:: none

    [Interface]
    PrivateKey = 8GboYh0YF3q/hJhoPFoL3HM/ObgOuC8YI6UXWsgWL2M=
    Address = 10.10.10.2/32, fd00:1234:abcd:ef09:10:2/128
    DNS = 192.168.1.254, fd00:1234:abcd:ef09:1:254

    [Peer]
    PublicKey = OwdegSTyhlpw7Dbpg8VSUBKXF9CxoQp2gAOdwgqtPVI=
    AllowedIPs = 0.0.0.0/0, ::/0
    Endpoint = opnsense.example.com:51820

An example server configuration file:

.. code-block:: none

    [Interface]
    Address = 10.10.10.1/24, fd00:1234:abcd:ef09:10:1/64
    ListenPort = 51820
    PrivateKey = YNqHwpcAmVj0lVzPSt3oUnL7cRPKB/geVxccs0C0kk0=

    [Peer]
    PublicKey = CLnGaiAfyf6kTBJKh0M529MnlqfFqoWJ5K4IAJ2+X08=
    AllowedIPs = 10.10.10.2/32, fd00:1234:abcd:ef09:10:2/128

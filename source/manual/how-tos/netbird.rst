==========================
NetBird Plugin Setup Guide
==========================

.. contents:: Index


------------
Introduction
------------

This guide explains how to install and configure the **NetBird** plugin (``os-netbird``) on OPNsense.
`NetBird <https://netbird.io/>`__ is an open-source, WireGuard-based peer-to-peer VPN that simplifies secure networking
between devices. The plugin allows OPNsense to join a NetBird Cloud or self-hosted network as a peer, routing peer, or
exit node.


------------
Installation
------------

1. Navigate to :menuselection:`System --> Firmware --> Plugins`.
2. Locate ``os-netbird`` in the list (select **Click to view the community plugins** if needed) and click **+** to
   install it.
3. Reload the page. :menuselection:`VPN --> NetBird` is now available with **Settings**, **Authentication**, **Status**,
   and **Log File**.


-------------
Configuration
-------------

Authentication
--------------

1. Go to :menuselection:`VPN --> NetBird --> Settings`, check **Enable**, and click **Apply** to start the service.
2. Go to :menuselection:`VPN --> NetBird --> Authentication` and enter:

   - **Management URL**: Base URL of the NetBird management server (defaults to ``https://api.netbird.io`` for NetBird
     Cloud, or enter your self-hosted URL such as ``https://netbird.example.com``).
   - **Setup Key**: UUID setup key generated in the NetBird management console to register OPNsense as a peer.

3. Click **Connect**.

.. Note::

    Once connected, OPNsense automatically clears the setup key from its configuration (*Registered (key cleared)*).
    While connected, two actions are available (both ask for confirmation before dropping the tunnel):

    - **Disconnect**: Takes the tunnel offline while preserving the peer's existing registration.
    - **Connect with new credentials**: Deregisters the firewall from its current NetBird network and
      registers it again in a single step using the new **Management URL** and **Setup Key** entered on the form,
      allowing remote network changes without disconnecting first. If the new credentials fail, the firewall remains
      disconnected because the previous registration was deleted—ensure you have alternative access to OPNsense.

Settings
--------

Configure daemon options under :menuselection:`VPN --> NetBird --> Settings` (toggle **advanced mode** to reveal
advanced fields) and click **Apply**.

.. tabs::

    .. tab:: General

        ======================== ============= ========================================================================
        **Option**               **Default**   **Description**
        ======================== ============= ========================================================================
        **Enable**               Unchecked     Enable and start the NetBird service.
        **Depend on (CARP)**     None          Only run NetBird while this firewall is ``MASTER`` for the selected CARP
                                               virtual IP. Leave empty on a single firewall.
        **WireGuard Port**       ``51820``     UDP listening port for ``wt0`` (``0`` for automatic selection). Change
                                               this if another WireGuard service uses ``51820``, and allow it inbound
                                               on WAN for direct connections.
        **MTU**                  ``1280``      *(advanced)* MTU for ``wt0`` (``576``–``8192``).
        **Force IP Mapping**     Empty         *(advanced)* Advertise static public IPv4 mappings instead of STUN
                                               discovery (``public-IP``, ``public-IP/local-IP``, or
                                               ``public-IP/interface``, e.g. ``203.0.113.10/em0``).
        **Interface Blacklist**  None          *(advanced)* Interfaces NetBird should ignore when discovering peer
                                               paths (such as internal VLANs or backup WANs).
        **Network Monitor**      Unchecked     *(advanced)* Reconnect automatically when host interfaces or routes
                                               change.
        **Disable Auto-Connect** Unchecked     *(advanced)* Do not connect automatically when the service starts
                                               (cannot be enabled when **Depend on (CARP)** is set).
        **Force Relay**          Unchecked     *(advanced)* Force all peer connections through relay servers.
        **Log Level**            ``info``      Syslog level (``fatal``, ``error``, ``warn``, ``info``, ``debug``,
                                               ``trace``).
        ======================== ============= ========================================================================

    .. tab:: Routing & Traffic Handling

        ============================= ================ ================================================================
        **Option**                    **Default**      **Description**
        ============================= ================ ================================================================
        **Traffic Handling**          NetBird mode     **NetBird mode (userspace filter and forwarder)** enforces
                                                       NetBird management policies (ACLs) and forwards routed networks
                                                       in userspace. **OPNsense mode (pf and kernel routing)** disables
                                                       NetBird's userspace firewall and forwarder so ``pf``, Source
                                                       NAT, and kernel routing handle traffic on ``wt0`` natively
                                                       (NetBird policies are **not** enforced on OPNsense).
        **Accept Server Routes**      Checked          *(NetBird mode)* Allow OPNsense to act as a routing peer or exit
                                                       node for routes assigned in NetBird Management.
        **Access LAN**                Checked          *(NetBird mode)* Allow remote peers to reach local OPNsense
                                                       subnets when acting as a routing peer or exit node.
        **Block Inbound Connections** Unchecked        *(advanced)* Block peer-initiated inbound connections (prevents
                                                       acting as a routing peer in NetBird mode; in OPNsense mode, only
                                                       disables NetBird's built-in SSH server).
        **Accept Client Routes**      Unchecked        Install routes advertised by other NetBird peers into OPNsense's
                                                       routing table.
        ============================= ================ ================================================================

        .. Warning::

            If another peer advertises an exit node (``0.0.0.0/0``) to OPNsense, enabling **Accept Client Routes** can
            override OPNsense's default gateway. Exclude OPNsense from exit-node distribution groups first.

    .. tab:: DNS

        ============================== ============= ==================================================================
        **Option**                     **Default**   **Description**
        ============================== ============= ==================================================================
        **Enable Host DNS Management** Unchecked     Allow NetBird to modify ``/etc/resolv.conf`` (conflicts with
                                                     OPNsense DNS management).
        ============================== ============= ==================================================================

        .. Tip::

            Leave this unchecked. To resolve NetBird hostnames in **NetBird mode**, add a domain entry under
            :menuselection:`Services --> Unbound DNS --> Query Forwarding` for your NetBird domain pointing to the
            second-to-last IP of your NetBird subnet (for example ``100.64.255.254`` for ``100.64.0.0/16``).

    .. tab:: NetBird Built-in SSH

        Visible in **advanced mode**; sub-options appear when **Enable** is checked.

        ==================================== ============= ============================================================
        **Option**                           **Default**   **Description**
        ==================================== ============= ============================================================
        **Enable**                           Unchecked     Allow incoming NetBird SSH connections.
        **Enable Root Login**                Unchecked     Allow ``root`` login over NetBird SSH.
        **Enable SFTP**                      Unchecked     Enable SFTP file transfers over NetBird SSH.
        **Enable Local Port Forwarding**     Unchecked     Allow local port forwarding over NetBird SSH.
        **Enable Remote Port Forwarding**    Unchecked     Allow remote port forwarding over NetBird SSH.
        **Enable SSH Authentication**        Checked       Require JWT authentication for NetBird SSH connections.
        ==================================== ============= ============================================================

        .. Warning::

            Built-in SSH bypasses and blocks standard OPNsense SSH for NetBird peers, and port-forwarded connections
            originate from the firewall itself (potentially bypassing ``pf`` rules). Disabling **Enable SSH
            Authentication** allows unauthenticated SSH from any reachable peer. Requires ``wt0`` ``pf`` rules allowing
            inbound TCP to ``NetBird address``.

    .. tab:: Post-Quantum

        ======================================= =======================================================================
        **Post-Quantum Protection**             **Description**
        ======================================= =======================================================================
        **Disabled** *(default)*                Standard WireGuard key exchange.
        **ML-KEM (permissive, recommended)**    Hybrid **X25519 + ML-KEM-1024** WireGuard pre-shared key exchange
                                                (experimental; requires NetBird v0.85.0+ on both peers) with fallback
                                                for peers without ML-KEM.
        **ML-KEM (strict)**                     Requires ML-KEM on every tunnel; peers without ML-KEM cannot connect.
        **Rosenpass (permissive, deprecated)**  Deprecated Rosenpass key exchange with non-Rosenpass fallback.
        **Rosenpass (strict, deprecated)**      Deprecated Rosenpass requiring all peers to run Rosenpass.
        ======================================= =======================================================================

        .. Note::

            Enable **ML-KEM (strict)** only once every peer OPNsense must reach runs ML-KEM (NetBird Management can
            also enforce an account-wide minimum). The initial exchange uses Signal (no extra WAN ports needed), while
            periodic rekeying uses **UDP port 51833** on ``wt0``—ensure ``wt0`` is assigned and ``pf`` allows inbound
            UDP ``51833`` to ``NetBird address``.


-----------------------
Assigning the Interface
-----------------------

Assigning ``wt0`` is required for **OPNsense mode**, for incoming access to services on OPNsense itself (such as the
Web GUI or Unbound DNS), and when enabling **ML-KEM** or **NetBird Built-in SSH**. It also creates the ``NetBird net``
and ``NetBird address`` firewall aliases.

.. Warning::

    Do **not** configure or manage ``wt0`` under :menuselection:`VPN --> WireGuard`; NetBird manages the interface and
    keys itself.

Once NetBird is enabled (which prepares a persistent ``wt0`` tunnel device across reboots and service stops), assign it
under :menuselection:`Interfaces --> Assignments` (see :doc:`/manual/interfaces`):

1. Go to :menuselection:`Interfaces --> Assignments` and click **+**.
2. Check **Enabled** and **Lock** (*Prevent interface removal*), set **Description** to ``NetBird``, and select
   ``wt0 (NetBird)`` as **Device**.
3. Leave **IPv4 Configuration Type** and **IPv6 Configuration Type** set to ``None`` (do not set an IP address or
   gateway). In **OPNsense mode**, set **MSS** to ``1280`` (or match your configured NetBird **MTU**) to clamp TCP MSS.
4. Click **Save** in the dialog, then click **Apply** on the Assignments page.


--------------
Firewall Rules
--------------

Configure rules under :menuselection:`Firewall --> Rules` (see :doc:`/manual/firewall`):

- **WAN (direct connections)**: Add a ``Pass`` rule with **Interface (rule)** set to ``WAN``, **Protocol** ``UDP``,
  **Destination** ``WAN address``, and **Destination Port** ``51820`` (or your configured **WireGuard Port**), then
  click **Save** and **Apply**. Without this rule, connections fall back to relays. (Deprecated Rosenpass may also
  require inbound UDP ports ``30000-65535`` on WAN; ML-KEM requires no extra WAN ports.)
- **NetBird interface (NetBird mode)**: To let NetBird's own policies govern access (including connections to OPNsense
  and ML-KEM key rotation), add a ``Pass`` rule with **Interface (rule)** set to ``NetBird`` allowing ``any`` protocol,
  source, and destination. If you use narrower ``pf`` rules instead, also allow inbound ``UDP`` port ``51833`` from
  ``NetBird net`` to ``NetBird address`` when **ML-KEM** is enabled.
- **NetBird interface (OPNsense mode)**: NetBird management policies are **not** enforced on OPNsense. Add explicit
  ``Pass`` rules on **Interface (rule)** ``NetBird`` for allowed sources (e.g. ``NetBird net``) and destinations, plus
  inbound ``UDP`` port ``51833`` to ``NetBird address`` when **ML-KEM** is enabled.

.. Note::

    To use OPNsense as a routing peer or exit node, you must also configure the corresponding **Network** (or **Exit
    Node** ``0.0.0.0/0``) and an **Access Control Policy** in the NetBird management console.


----------------------------------
Network Address Translation (SNAT)
----------------------------------

- **NetBird mode**: When **Accept Server Routes** (and **Access LAN** for local subnets) is enabled, NetBird's
  userspace forwarder forwards and masquerades routed and exit-node traffic automatically; no manual Source NAT rule is
  required.
- **OPNsense mode (Exit Node)**: To masquerade exit-node traffic leaving WAN (see :doc:`/manual/nat`):

  1. Go to :menuselection:`Firewall --> NAT --> Source NAT`, set **Mode** to ``Hybrid Source NAT rule generation``, and
     click **Apply**.
  2. Click **+**, set **Interface** to ``WAN`` and **Source Address** to ``NetBird net`` (or an alias including remote
     routed subnets), leave **Translate Source IP** empty (*Interface address*), click **Save**, and click **Apply**.

  (If routed LAN hosts do not use OPNsense as their default gateway, either add a static route for your NetBird subnet
  via OPNsense or add a similar Source NAT rule on that LAN interface.)

.. Tip::

    If NetBird clients on internal LANs behind OPNsense fall back to relayed connections due to source-port
    randomization, add a :menuselection:`Firewall --> NAT --> Source NAT` rule (in ``Hybrid`` mode) on ``WAN`` for
    ``UDP`` from those internal host(s) with **Static-port** checked (and optionally **Endpoint Independent** checked),
    apply, clear existing states under :menuselection:`Firewall --> Diagnostics --> States`, and restart the client.


------------------------
High Availability (CARP)
------------------------

In an active/passive :doc:`/manual/hacarp` pair, NetBird can track a CARP virtual IP (:doc:`/manual/firewall_vip`) so
the daemon only runs on the active ``MASTER`` node and stops automatically on ``BACKUP`` nodes:

1. On **each** firewall independently, enable NetBird under :menuselection:`VPN --> NetBird --> Settings` (leave
   **Depend on (CARP)** empty initially) and register the node under
   :menuselection:`VPN --> NetBird --> Authentication` so each node has its own NetBird peer identity. Registration is
   blocked while a node is held stopped in CARP standby, so register before setting **Depend on (CARP)** or while the
   node is ``MASTER``.
2. In the NetBird management console, place both OPNsense peers in the same peer group (or assign both as routing peers
   for the same **Network** or **Exit Node**) so routes and policies fail over seamlessly.
3. Under :menuselection:`VPN --> NetBird --> Settings`, select your CARP virtual IP in **Depend on (CARP)** (ensure
   **Disable Auto-Connect** is unchecked) and click **Apply**.
4. *(Optional)* To replicate settings from the primary node, enable **NetBird** **and** **Virtual IPs** under
   :menuselection:`System --> High Availability --> Settings`, then synchronize from
   :menuselection:`System --> High Availability --> Status`.

.. Note::

    - **Virtual IPs** must be synchronized alongside **NetBird** so the selected CARP virtual IP exists on the backup
      node; peer authentication keys are not synchronized.
    - The persistent ``wt0`` device remains present on standby nodes while the daemon is stopped, keeping interface
      assignments and firewall rules intact on both firewalls.


-------------------------
Monitoring, Widget & Logs
-------------------------

- **Status**: :menuselection:`VPN --> NetBird --> Status` shows daemon and control-plane health alongside a sortable
  **Peers** table (connection type, ICE candidates, latency, transfer, last handshake, advertised networks, and
  post-quantum status) with manual **Refresh** and 10-second **Auto-refresh**.
- **Dashboard Widget**: Add the **NetBird** widget under :menuselection:`Lobby --> Dashboard` (see
  :doc:`/manual/dashboard`) to display online status, version, FQDN, NetBird IP, Signal, relays, and connected peers.
- **Logs**: View daemon syslog entries under :menuselection:`VPN --> NetBird --> Log File` (temporarily set **Log
  Level** to ``debug`` or ``trace`` under **Settings** for deeper troubleshooting).

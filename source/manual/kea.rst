==================
KEA DHCP
==================

.. contents:: Index

Kea is the next generation of DHCP software, developed by Internet Systems Consortium (ISC).

It is considered the replacement for `ISC-DHCP` in larger HA enabled setups
and synergizes well with `radvd` for HA enabled router advertisements.

Dynamic lease registration from KEA into local DNS services is not supported. Static reservations can be
registered when the DNS service is restarted; see :ref:`kea-static-dns-registration`.

-------------------------
Control Agent
-------------------------

The Kea Control Agent (CA) is a daemon which exposes a RESTful control interface for managing Kea servers.
When building a high available dhcp setup, the control agent is a requirement for these kind of setups.

==================================== ==================================================================================================================
**Option**                           **Description**
==================================== ==================================================================================================================
Enabled                              Enable control agent
Bind address                         Address on which the RESTful interface should be available, usually this is localhost (127.0.0.1)
Bind port                            Choose an unused port for communication here.
==================================== ==================================================================================================================

.. Note::

  Although the control agent is required to use high availability peers, it does not have to listen on
  a non loopback address. The peer configuration by default uses the so called "Multi-Threaded Configuration (HA+MT)",
  in which case it starts a separate listener for the HA communication.

-------------------------
DDNS Agent
-------------------------

The Kea DHCP DDNS (D2) server is a middleware between the DHCP servers, and authoritative DNS servers.
Enabling it is a requirement if dynamic DNS updates (RFC2136) should be sent when clients are assigned an IP address in configured subnets.

==================================== ==================================================================================================================
**Option**                            **Description**
==================================== ==================================================================================================================
Enabled                              Enable DDNS server. To send updates to an authoritative nameserver, configure Dynamic DNS
                                     inside the DHCPv4 and DHCPv6 subnets.
Manual config                        Disable configuration file generation and manage the file (/usr/local/etc/kea/kea-dhcp-ddns.conf) manually.
Bind address                         Address on which the DHCP DDNS server interface should be available; usually this is localhost (127.0.0.1).
Bind port                            Portnumber to use for the DHCP DDNS server interface; default is 53001.
==================================== ==================================================================================================================


-------------------------
Kea DHCPv4/v6
-------------------------

This is the DHCPv4/v6 service available in KEA, which offers the following tab sheets with their corresponding settings:

.. tabs::

    .. tab:: Settings (DHCPv4/v6)

        ========================================= ====================================================================================
        **Option**                                **Description**
        ========================================= ====================================================================================
        **Service**
        Enabled                                   Enable DHCPv4/v6 server.
        Manual config                             Disable configuration file generation and manage the file
                                                  (/usr/local/etc/kea/kea-dhcp4.conf) or
                                                  (/usr/local/etc/kea/kea-dhcp6.conf) manually.
        **General settings**
        Interfaces                                Select interfaces to listen on.
        Valid lifetime                            Defines how long the addresses (leases) given out by the server are valid (in seconds)
        Firewall rules                            Automatically add a basic set of firewall rules to allow dhcp traffic, more fine grained
                                                  controls can be offered manually when disabling this option.
        Socket type** (DHCPv4 only)               Socket type used for DHCP communication.
        Socket retries                            Sometimes interfaces can be slow to come up or be unavailable temporarily.
                                                  This option defines how many times KEA should retry the socket binding.
        Socket retry wait time                    Defines the wait time in milliseconds between socket retry attempts.
        Decline Probation Period                  Defines how long an address that has been detected as duplicate via DHCPDECLINE will be prevented to be given out to other clients.
        MAC sources (DHCPv6 only)                 The DHCPv6 protocol does not provide any completely reliable way to retrieve hardware addresses of clients.
                                                  To mitigate that issue, a number of mechanisms are available. Each of these mechanisms works in certain cases,
                                                  but may not in others. Whether the mechanism works in a particular deployment is somewhat dependent on the
                                                  network topology and the technologies used. Please note that this influences PD route installation, since
                                                  the source MAC address of the client is required to target the link-local route. It also influences MAC
                                                  based reservations.
        **Lease Expiration**
        Affinity lifetime                         Defines in seconds for how long a returning client will be able to retrieve the same lease.
        Reclamation delay                         The interval in seconds between the completion of the previous reclamation cycle and the start of the next one.
        Reclamation initiation                    This parameter controls the server wait time in seconds between each lease reclamation procedure.
        Maximum reclamation time                  Defines an upper limit in milliseconds to the length of time a lease reclamation procedure may take. Use "0" to disable the time limit.
        Maximum reclamation leases                Defines the maximum number of reclaimed leases that can be processed at one time. Use "0" to set it to unlimited.
        Cleanup circles                           This parameter specifies how many consecutive clean-up cycles must end with remaining leases to be processed before a warning is printed.
        **High Availability**
        Enabled                                   Enable High availability hook, requires the Control Agent to be enabled as well.
        This server name                          The name of this server, should match with one of the entries in the HA peers.
                                                  Leave empty to use this machines hostname
        Max Unacked clients                       This specifies the number of clients which send messages to the partner but appear to
                                                  not receive any response. A higher value needs a busier environment in order to consider
                                                  a member down, when set to 0, any network disruption will cause a failover to happen.
        ========================================= ====================================================================================

    .. tab:: Subnets (DHCPv4/v6)

        **DHCPv4**

        ========================================= ====================================================================================
        **Option**                                **Description**
        ========================================= ====================================================================================
        **Shared Networks (advanced)**
        Interface                                 Bind the subnet to an interface. Subnets on the same interface form a shared network.
        Match Code                                DHCP option that a client must send to use this subnet.
        Match Encoding                            Encoding used to compare the DHCP option value.
        Match Data                                Value the selected DHCP option must contain.
        **Subnet**
        Subnet                                    Subnet to use, should be large enough to hold the specified pools and reservations
        Description                               You may enter a description here for your reference (not parsed).
        Pools                                     List of pools, one per line in range or subnet format (e.g. 192.168.0.100 - 192.168.0.200 , 192.0.2.64/26). Leave this blank if you do not want to offer dynamic leases (i.e: "Deny unknown clients")
        Valid lifetime                            Valid lifetime for this subnet scope.
        Match client-id                           By default, KEA uses client-identifiers instead of MAC addresses to locate clients,
                                                  disabling this option changes back to matching on MAC address which is used by most dhcp implementations.
        **DHCP option data**
        Auto collect option data                  Automatically update option data for relevant attributes as routers,
                                                  dns servers and ntp servers when applying settings from the gui.
        Routers (gateway)                         Default gateways to offer to the clients
        Static routes                             Static routes that the client should install in its routing cache, defined as dest-ip1,router-ip1,dest-ip2,router-ip2
        DNS servers                               DNS servers to offer to the clients
        Domain name                               The domain name to offer to the client, set to this firewall's domain name when left empty
        Domain search                             The domain search list to offer to the client
        NTP servers                               Specifies a list of IP addresses indicating NTP (RFC 5905) servers available to the client.
        Time servers                              Specifies a list of RFC 868 time servers available to the client.
        TFTP server                               TFTP server address or FQDN
        TFTP bootfile name                        Boot filename to request
        IPv6-only Preferred (Option 108)          The number of seconds for which the client should disable DHCPv4. The minimum value is 300 seconds.
        Options                                   Select custom DHCPv4 options that were created in the options tab.
        **Boot settings**
        Next server                               Boot server IPv4 address sent in the BOOTP siaddr field.
        Server hostname                           Boot server hostname sent in the BOOTP sname field (maximum 63 bytes).
        Boot filename                             Boot filename sent in the BOOTP file field (maximum 127 bytes).
        **Dynamic DNS**
        DNS forward zone                          DNS zone where DHCP clients should be registered (e.g. "home.arpa.").
        DNS reverse zone                          Full reverse DNS zone receiving PTR updates (e.g. "200.10.10.in-addr.arpa.").
        DNS qualifying suffix                     If a DHCP client only sends a hostname in option 81, append this suffix to create an FQDN (e.g. "home.arpa.").
                                                  Also defines the domain for :ref:`kea-static-dns-registration`.
        DNS server address                        Authoritative DNS server receiving dynamic updates.
        DNS server port                           Port of the authoritative DNS server receiving dynamic updates. Leave empty to use default (53).
        TSIG key name                             TSIG key name used for secure DNS updates.
        TSIG key secret                           Base64 encoded TSIG key secret.
        TSIG key algorithm                        Algorithm used for TSIG authentication with the DNS server (e.g. hmac-sha256)
        Override no update                        Ignores the client's wishes for no DDNS updates to be performed.
        Override client update                    Ignores the client's delegation requests. Causes Kea to perform Dynamic DNS updates
                                                  even though the client indicated its intention to perform the updates itself.
        Update on renew                           Instructs the server to always update the DNS information when a lease is renewed, even if its DNS information has not changed.
                                                  This allows Kea to self-heal if it was previously unable to add DNS entries or they were somehow lost by the DNS server.
                                                  May impact performance, especially for servers with numerous clients that renew often.
        Conflict resolution mode                  Controls how DDNS conflicts with DHCID records are handled. The default enforces client ownership via DHCID.
        ========================================= ====================================================================================

        **DHCPv6**

        ========================================= ====================================================================================
        **Option**                                **Description**
        ========================================= ====================================================================================
        Subnet                                    Subnet to use, should be large enough to hold the specified pools and reservations
        Interface                                 Select which interface this subnet belongs to
        Dynamic Prefix                            Use the identity association prefix allocated to this interface and generate subnet and pools automatically.
                                                  DHCP options that are not auto collected are unaffected by prefix changes and remain static.
        Allocator                                 Select allocator method to use when offering leases to clients.
        PD Allocator                              Select allocator method to use when offering prefix delegations to clients
        Description                               You may enter a description here for your reference (not parsed).
        Pools                                     List of pools, one per line in range or subnet format (e.g. 2001:db8:1::-2001:db8:1::100, 2001:db8:1::/80). Leave this blank if you do not want to offer dynamic leases (i.e: "Deny unknown clients")
        Valid lifetime                            Valid lifetime for this subnet scope.
        **DHCP option data**
        Auto collect option data                  Automatically update option data for relevant attributes such as dns servers when applying settings from the gui.
                                                  When using a dynamic prefix in a subnet, this will set the correct primary IP address automatically.
        DNS servers                               DNS servers to offer to the clients
        Domain search                             The domain search list to offer to the client
        Options                                   Select custom DHCPv6 options that were created in the options tab.
        **Dynamic DNS**
        DNS forward zone                          DNS zone where DHCP clients should be registered (e.g. "home.arpa.").
        DNS reverse zone                          Full reverse DNS zone receiving PTR updates (e.g. "8.b.d.0.1.0.0.2.ip6.arpa."). 
                                                  This will not be dynamically adjusted if the subnet is configured with a dynamic prefix.
        DNS qualifying suffix                     If a DHCP client only sends a hostname in option 81, append this suffix to create an FQDN (e.g. "home.arpa.").
                                                  Also defines the domain for :ref:`kea-static-dns-registration`.
        DNS server address                        Authoritative DNS server receiving dynamic updates.
        DNS server port                           Port of the authoritative DNS server receiving dynamic updates. Leave empty to use default (53).
        TSIG key name                             TSIG key name used for secure DNS updates.
        TSIG key secret                           Base64 encoded TSIG key secret.
        TSIG key algorithm                        Algorithm used for TSIG authentication with the DNS server (e.g. hmac-sha256)
        Override no update                        Ignores the client's wishes for no DDNS updates to be performed.
        Override client update                    Ignores the client's delegation requests. Causes Kea to perform Dynamic DNS updates
                                                  even though the client indicated its intention to perform the updates itself.
        Update on renew                           Instructs the server to always update the DNS information when a lease is renewed, even if its DNS information has not changed.
                                                  This allows Kea to self-heal if it was previously unable to add DNS entries or they were somehow lost by the DNS server.
                                                  May impact performance, especially for servers with numerous clients that renew often.
        Conflict resolution mode                  Controls how DDNS conflicts with DHCID records are handled. The default enforces client ownership via DHCID.
        ========================================= ====================================================================================

    .. tab:: PD Pools (DHCPv6)

        ========================================= ====================================================================================
        **Option**                                **Description**
        ========================================= ====================================================================================
        Subnet                                    Subnet to use, should be large enough to hold the specified prefix.
        Prefix                                    The prefix that will be used as prefix delegation pool.
        Prefix length                             The length of the prefix for the prefix delegation pool.
        Delegated length                          The length of each delegated prefix offered via the prefix delegation pool.
        Description                               You may enter a description here for your reference (not parsed).
        ========================================= ====================================================================================

    .. tab:: Reservations (DHCPv4/v6)

        **DHCPv4**

        ========================================= ====================================================================================
        **Option**                                **Description**
        ========================================= ====================================================================================
        Subnet                                    Subnet this reservation belongs to
        IP address                                IP address to offer to the client
        MAC address                               MAC address of the client in question
        Client ID                                 ID of the client in question. Per default this is preferred over MAC addresses.
                                                  Disable "Match client-id" in the subnet to skip the Client ID.
        Hostname                                  Offer a hostname to the client
        Description                               You may enter a description here for your reference (not parsed).
        **DHCP option data**
        Auto collect option data                  Automatically update option data for relevant attributes as routers,
                                                  dns servers and ntp servers when applying settings from the gui.
        Routers (gateway)                         Default gateways to offer to the clients
        Static routes                             Static routes that the client should install in its routing cache, defined as dest-ip1,router-ip1,dest-ip2,router-ip2
        DNS servers                               DNS servers to offer to the clients
        Domain name                               The domain name to offer to the client, set to this firewall's domain name when left empty
        Domain search                             The domain search list to offer to the client
        NTP servers                               Specifies a list of IP addresses indicating NTP (RFC 5905) servers available to the client.
        Time servers                              Specifies a list of RFC 868 time servers available to the client.
        TFTP server                               TFTP server address or FQDN
        TFTP bootfile name                        Boot filename to request
        Options                                   Select custom DHCPv4 options that were created in the options tab.
        **Boot settings**
        Next server                               Boot server IPv4 address sent in the BOOTP siaddr field.
        Server hostname                           Boot server hostname sent in the BOOTP sname field (maximum 63 bytes).
        Boot filename                             Boot filename sent in the BOOTP file field (maximum 127 bytes).
        ========================================= ====================================================================================

        **DHCPv6**

        ========================================= ====================================================================================
        **Option**                                **Description**
        ========================================= ====================================================================================
        Subnet                                    Subnet this reservation belongs to
        IP address                                IP address to offer to the client
        MAC address                               MAC address of the client in question
        DUID                                      DUID of the client in question
        Hostname                                  Offer a hostname to the client
        Domain search                             The domain search list to offer to the client
        Options                                   Select custom DHCPv6 options that were created in the options tab.
        Description                               You may enter a description here for your reference (not parsed).
        ========================================= ====================================================================================

    .. tab:: Options (DHCPv4/v6)

        ========================================= ====================================================================================
        **Option**                                **Description**
        ========================================= ====================================================================================
        Description                               You must enter a description here. It is used to reference this option inside reservations and subnets.
        **Match DHCP option**
        Match Code                                The server will only send the option defined in "Set DHCP option" if a client first
                                                  sends the option defined in "Match DHCP option". Leave empty to always send the option.
        Match Encoding                            Encoding used to evaluate the match condition. "Hex" supports all encapsulated and structured
                                                  options generically via payload in hexadecimal byte pairs.
        Match Data                                Data to match against the selected DHCP option.
        **Set DHCP option**
        Set Code                                  DHCP option to offer to the client.
        Set Encoding                              Choose the encoding type. "Hex" supports all encapsulated and structured options
                                                  generically via payload in hexadecimal byte pairs.
        Set Data                                  Payload to send to a client.
        Force                                     Always send the option, also when the client does not ask for it in the parameter request list.
        ========================================= ====================================================================================


    .. tab:: HA Peers (DHCPv4/DHCPv6)

        ========================================= ====================================================================================
        **Option**                                **Description**
        ========================================= ====================================================================================
        Name                                      Peer name, there should be one entry matching this machines "This server name"
        Role                                      This peers role
        Url                           	          This specifies the URL of our server instance, which should use a different port than the control agent. For example http://my-host:8001/
        ========================================= ====================================================================================

        .. Note:: Define HA peers for this cluster. All nodes should contain the exact same definitions (usually two hosts, a :code:`primary` and a :code:`standby` host)
    

-------------------------
Configuration examples
-------------------------


.. _kea-dhcpv4-ha:

DHCPv4 for medium/large HA setups
------------------------------------------

KEA DHCPs main strength is the ability to synchronize leases between multiple servers,
which makes it ideal for medium to large HA setups (more than 1000 unique clients) where you cannot use Dnsmasq DHCP.

As example we configure a network with two KEA DHCP instances on a master and backup OPNsense.

To configure KEA with a minimal HA setup for LAN using the :code:`192.168.1.0/24` network follow these steps:

LAN Network:
    - CARP IPv4 address: ``192.168.1.1/24``
    - Master IPv4 address: ``192.168.1.2/24``
    - Backup IPv4 address: ``192.168.1.3/24``

.. Attention::

    All configuration must be done on the master, and afterwards synchronized to the backup via :menuselection:`System: --> High Availability --> Status`

- Go to :menuselection:`Services --> KEA DHCP --> Control Agent`:

==================================  =======================================================================================================
**Option**                          **Value**
==================================  =======================================================================================================
Enabled                             ``X``
Bind address                        ``127.0.0.1``
Bind port                           ``8000``
==================================  =======================================================================================================

- Press **Apply** then go to :menuselection:`Services --> KEA DHCP --> KEA DHCPv4` and follow through these tabs:

.. tabs::

    .. tab:: Settings

        ==================================  =======================================================================================================
        **Option**                          **Value**
        ==================================  =======================================================================================================
        **Service**
        Enabled                             ``X``

        **General settings**
        Interfaces                          ``LAN``
        Firewall rules**                    ``X``

        **High Availability**
        Enabled                             ``X``
        This server name                    (It is highly recommended to use the offered default value)
        ==================================  =======================================================================================================

        - Press **Apply** and go to **Subnets**

    .. tab:: Subnets

        ==================================  =======================================================================================================
        **Option**                          **Value**
        ==================================  =======================================================================================================
        Subnet                              ``192.168.1.0/24``
        Pools                               ``192.168.1.100 - 192.168.1.199``

        **DHCP option data**
        Auto collect option data            (This must be unchecked for HA)
        Routers (gateway)                   ``192.168.1.1`` (use the LAN CARP IP address)
        DNS servers                         ``192.168.1.1`` (use the LAN CARP IP address)
        ==================================  =======================================================================================================

        - Press **Save** and go to **HA Peers**

    .. tab:: HA Peers

        - First entry:

        ==================================  =======================================================================================================
        **Option**                          **Value**
        ==================================  =======================================================================================================
        Name                                (Use the name that is displayed in the settings Tab for "This server name" on the master)
        Role                                ``primary``
        URL                                 ``http://192.168.1.2:8001/`` (Use the LAN interface IP of the master,
                                            the port must be different than the control agent)
        ==================================  =======================================================================================================

        - Second entry:

        ==================================  =======================================================================================================
        **Option**                          **Value**
        ==================================  =======================================================================================================
        Name                                (Use the name that is displayed in the settings Tab for "This server name" on the backup)
        Role                                ``standby``
        URL                                 ``http://192.168.1.3:8001/`` (Use the LAN interface IP of the backup,
                                            the port must be different than the control agent)
        ==================================  =======================================================================================================

        - Press **Save** and **Apply**

Now the initial configuration is finished, and we synchronize it with the backup server. Both servers will always share the exact same configuration.

Go to :menuselection:`System: --> High Availability --> Settings` and ensure that KEA is selected in **Services to synchronize**.

Then go to :menuselection:`System: --> High Availability --> Status` and press **Synchronize and reconfigure all**.

Immediately afterwards, KEA will be active on both master and backup, and a bidirectional lease synchronization will be configured.


Multiple IPv4 subnets on one interface
---------------------------------------

A shared network can assign clients on one VLAN to different IPv4 subnets based on a DHCP option. For example, managed
devices from two entities can share an 802.1X-secured VLAN and retain common access to central resources, while entity-specific
subnets drive local firewall policy.

.. Attention::

    This is a highly advanced use case that requires full control over the client DHCP options, routing, and firewall policy.
    Since client-supplied DHCP options can be spoofed, do not use the match as the only security control.

Enable advanced mode and create both subnets with the same **Interface**:

==================================  ====================================  ====================================
**Option**                          **Entity A**                          **Entity B**
==================================  ====================================  ====================================
Interface                           ``LAN``                               ``LAN``
Match Code                          ``user-class [77]``                   ``user-class [77]``
Match Encoding                      ``hex``                               ``hex``
Match Data                          ``08656E746974792D61``                ``08656E746974792D62``
Subnet                              ``192.168.1.0/24``                    ``192.168.2.0/24``
Pools                               ``192.168.1.100-192.168.1.199``       ``192.168.2.100-192.168.2.199``
Routers (gateway)                   ``192.168.1.1``                       ``192.168.2.1``
==================================  ====================================  ====================================

.. Note::

    In the match data, ``08`` specifies an eight-byte string. The remaining bytes decode to ``entity-a``
    (``656E746974792D61``) or ``entity-b`` (``656E746974792D62``).

Configure the managed clients to send the matching value, then use the two source networks in firewall rules to grant the required
local access. Clients without a matching value cannot use either subnet.


DHCP boot
-------------------------

For network boot, **Boot settings** in a DHCPv4 subnet or reservation populate the fixed BOOTP fields:
**Next server** (``siaddr``), **Server hostname** (``sname``), and **Boot filename** (``file``).
Reservation values override the corresponding subnet settings for that client.

The **TFTP server** and **TFTP bootfile name** fields under **DHCP option data** send DHCP options 66 and 67 instead.
These are separate from the BOOTP fields; use the settings your boot client supports.


DHCP Options
-------------------------

Each subnet and reservation has an DHCP option data list available. If `Auto collect option data` is enabled, some DHCP options like router, DNS server and system domain
are added automatically. Additional fields can be filled out with other common options.

In cases where more advanced DHCP options need to be sent, you can use the **Options** tab found in :menuselection:`Services --> KEA DHCP --> KEA DHCPv4` and
:menuselection:`Services --> KEA DHCP --> KEA DHCPv6`.

When adding a new option, you can enter matching and setting parameters:

    - When matching a DHCP option, a client class with a test is created. The set option will only be sent to clients that pass the test.
    - When setting a DHCP option, the payload will be sent unconditionally if no match exists in the same input mask.

To send a created option, attach it to a reservation or subnet in their respective tabs with the available **Options** dropdown menu.

Combining both set and match enables you to create multiple options with the same code, but different payloads.
A common example is matching based on client architecture and sending a specific boot file as payload:

- Go to :menuselection:`Services --> KEA DHCP --> KEA DHCPv4` and follow through these tabs:

.. tabs::

    .. tab:: Option

        Create an option for BIOS boot:

        ========================================= ====================================================================================
        **Option**                                **Description**
        ========================================= ====================================================================================
        Description                               ``option-bios-bootfile``
        **Match DHCP option**
        Match Code                                ``client-system [93]``
        Match Encoding                            ``uint16``
        Match Data                                ``0``
        **Set DHCP option**
        Set Code                                  ``bootfile-name [67]``
        Set Encoding                              ``string``
        Set Data                                  ``undionly.kpxe``
        ========================================= ====================================================================================

        Create an option for EFI boot:

        ========================================= ====================================================================================
        **Option**                                **Description**
        ========================================= ====================================================================================
        Description                               ``option-efi-bootfile``
        **Match DHCP option**
        Match Code                                ``client-system [93]``
        Match Encoding                            ``uint16``
        Match Data                                ``7``
        **Set DHCP option**
        Set Code                                  ``bootfile-name [67]``
        Set Encoding                              ``string``
        Set Data                                  ``snponly.efi``
        ========================================= ====================================================================================

        - Press **Save** and go to **Subnets**

    .. tab:: Subnets

        Select an available subnet, and add the **Options** you created:

        ==================================  =======================================================================================================
        **Option**                          **Value**
        ==================================  =======================================================================================================
        Options                             ``option-bios-bootfile``, ``option-efi-bootfile``
        ==================================  =======================================================================================================

        - Press **Save** and **Apply**


With this configuration, any client that sends ``client-system [93]`` containing the value ``0`` will be provided with ``bootfile-name [67]`` and ``undionly.kpxe``.
The same logic applies to the efi bootfile.


.. Note::

    Matching is optional, leave it empty to send the option out to any client in the subnet it is attached to.


.. Tip::

    Any option can be sent as user defined hex. This helps for structured and encapsulated options that may have multiple types or are binary blobs.
    A common example is ``vendor specific [43]``, which is used for vendor specific information.
    Just as with the bootfiles example, if you match client specific option codes, you can send out different vendor specific option codes in the same subnet.


.. _kea-static-dns-registration:

Static reservation DNS registration
-----------------------------------

To register KEA reservations in a local DNS service, enable **Register DHCP Static Mappings** in that service.
The corresponding KEA DHCPv4 or DHCPv6 server must be enabled, and each reservation must have a valid hostname
and an IP address.

Set **DNS qualifying suffix** in the reservation's subnet to choose the registration domain. For example,
a reservation named ``printer`` with suffix ``home.arpa`` is registered as ``printer.home.arpa``.
If the suffix is empty, the firewall's system domain is used instead.

The qualifying suffix aligns with KEA's own DDNS naming model. DHCP **Domain name** and **Domain search** options
configure client name resolution and may differ from the registration domain. Neither subnet nor reservation
DHCP options determine the domain used for static DNS registration.

.. Note::

    Static registration is skipped for any subnet with a DDNS **DNS server address** configured, even when the
    DDNS Agent is disabled. This avoids local static records shadowing records managed on the authoritative
    DNS server. Leave that address empty when using local static registration only; the DDNS Agent can remain disabled.

Restart the local DNS service after changing reservations or their subnet's qualifying suffix.


Dynamic DNS (RFC2136)
-------------------------

KEA allows registering client FQDNs via dynamic DNS (RFC2136) to an authoritative DNS server.

Such an authoritative DNS server will be ISC BIND or an alternative like PowerDNS. Recursive DNS servers like Dnsmasq or Unbound are not able to fulfill this role.

.. Tip::

    The OPNsense Business Edition includes :doc:`Authoritative DNS </vendor/deciso/opndns>` with RFC2136 support.


When clients register their IP address, the DHCP server will receive a `Client FQDN` (DHCP option 81) that either contains a client hostname or an FQDN.
In cases where clients only send a hostname, using the DNS qualifying suffix will construct an FQDN and force an update anyway.

.. Attention::

    The client is responsible to send the Dynamic DNS update request via DHCP option 81. Only with this payload, the hostname will be registered in a forward zone.
    Clients that do not send any hostname cannot be registered, the administrator must ensure all of their devices have unique hostnames configured.


As an example setup, we have configured a zone like this in ISC BIND.
The example taken from the `KEA DDNS <https://kea.readthedocs.io/en/latest/arm/ddns.html>`_ documentation:

.. code::

    :
    key "key.four.example.com." {
        algorithm hmac-sha224;
        secret "bZEG7Ow8OgAUPfLWV3aAUQ==";
    };
    :


To configure the forward zone for a DHCPv4 range, go to :menuselection:`Services --> KEA DHCP --> KEA DHCPv4` and select a subnet:

==================================  =======================================================================================================
**Option**                          **Value**
==================================  =======================================================================================================
Subnet                              ``192.168.1.0/24``
Pools                               ``192.168.1.100 - 192.168.1.199``

**DHCP option data**
Auto collect option data            (This must be unchecked)
Routers (gateway)                   ``192.168.1.1``
DNS servers                         ``192.168.1.1``
Domain name                         ``four.example.com``

**Dynamic DNS**
DNS forward zone                    ``four.example.com.``
DNS qualifying suffix               ``four.example.com.``  (optional, use if your clients do not send an FQDN via DHCP option 81)
DNS server                          ``203.0.113.1``
TSIG key name                       ``key.four.example.com.``
TSIG key secret                     ``bZEG7Ow8OgAUPfLWV3aAUQ==``
TSIG key algorithm                  ``hmac-sha224``
==================================  =======================================================================================================

Next, enable the KEA DDNS Agent. Go to :menuselection:`Services --> KEA DHCP --> DDNS Agent`:

==================================  =======================================================================================================
**Option**                          **Value**
==================================  =======================================================================================================
Enabled                             ``X``
Bind address                        ``127.0.0.1``
Bind port                           ``53001``
==================================  =======================================================================================================

After applying the configuration, the DHCP servers construct DDNS update requests, known as NameChangeRequests (NCRs), based on DHCP lease change events and then post them to the DDNS Agent.
The DDNS Agent attempts to match each request to the appropriate DNS server and carries out the necessary conversation with those servers to update the DNS data.

.. Note::

    The `TSIG key name` must be unique per `DNS forward zone`. If you configure multiple subnets with an identical `DNS forward zone`,
    but different `TSIG key names` and `TSIG key secrets`, only the first one will be taken into account.
    Best practice would be creating one unique `DNS forward zone` per subnet, each with a unique `TSIG key name`.

.. Attention::

    Only subnets that have a DNS server configured will send DDNS updates.


For reverse zone updates enable the advanced mode inside a subnet. Add your `DNS reverse zone` to the existing forward configuration. Please note that reverse zone updates will be sent to the
same DNS server as the forward zone updates.

Some clients might send client specific flags to avoid reverse zone updates. You can override that behavior with `Override no update` and `Override client update`.


Prefix Delegation (IA_PD)
------------------------------------------

Kea supports prefix delegation with static or dynamic prefixes.
A prefix delegation is most commonly used for router behind router setups, yet also in client implementations that run their own VMs.


Route Installation
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Whenever an ``IA_PD`` lease is acknowledged, a route targeting the link-local address of the requesting DHCPv6 client will be automatically installed.

The Kea prefix watcher uses :doc:`hostwatch` to look up the client's IPv6 link-local address, falling back to the kernel NDP table when Hostwatch is not running.

Since lease files are synchronized in high availability mode, the routes will also be installed and cleaned up on both peers.

.. Note::

    If the MAC address for a client route installation is not found, take a look at the *MAC sources* option in the general DHCPv6 settings. It influences how client
    MAC addresses are constructed per default. The current default ``ipv6-link-local`` will construct the MAC out of an EUI-64 link-local address.
    This should work for most clients, yet if they use random link-local addresses, ``duid`` would be the next best option.


Static Prefix
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

As an example setup, we will use unique local addresses (ULA) to lease an ``IA_NA`` address (/128 IPv6 address) and a ``IA_PD`` prefix (/56 IPv6 prefix) to a requesting client.

Prefix: ``fd80::/48``

- Go to :menuselection:`Services --> KEA DHCP --> KEA DHCPv6` and follow through these tabs:

.. tabs::

    .. tab:: Settings

        ==================================  =======================================================================================================
        **Option**                          **Value**
        ==================================  =======================================================================================================
        **Service**
        Enabled                             ``X``

        **General settings**
        Interfaces                          ``LAN``
        Firewall rules                      ``X``
        ==================================  =======================================================================================================

    .. tab:: Subnets

        For the ``IA_NA`` address pool, we take the first /52 prefix (``fd80::/52``) of the available /48 prefix (``fd80::/48``)

        ==================================  =======================================================================================================
        **Option**                          **Value**
        ==================================  =======================================================================================================
        Subnet                              ``fd80::/48``
        Pools                               ``fd80::100 - fd80::199`` (/52 will be auto calculated via the pool)
        ==================================  =======================================================================================================

    .. tab:: PD Pools

        For the ``IA_PD`` pool, we take the second /52 prefix (``fd80:0:0:1000::/52``), and lease up to 16 prefixes (``fd80:0:0:1000::/56 - fd80:0:0:10F0::/56``) to clients.

        ==================================  =======================================================================================================
        **Option**                          **Value**
        ==================================  =======================================================================================================
        Subnet                              ``fd80::/48``
        Prefix                              ``fd80:0:0:1000::``
        Prefix length                       ``52``
        Delegated length                    ``56``
        ==================================  =======================================================================================================

After applying the configuration, clients will receive an ``IA_NA`` address (e.g., ``fd80::100/128``) and an ``IA_PD`` prefix (e.g., ``fd80:0:0:1000::/56``).


Dynamic Prefix
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

As an example setup, our provider has provided us a prefix via DHCPv6 on our WAN interface.

Prefix: ``2001:db8:1234::/56``

We will use ``Identity association`` mode to carve out a prefix on LAN that is big enough to host a PD pool.

- Go to :menuselection:`Interfaces --> Assignments`, edit each listed interface and set the following configuration:

.. tabs::

    .. tab:: LAN

        To reserve a prefix range, the combination of the hexadecimal value `Assign prefix ID` and the decimal length value `Reserved prefix range` is used.
        On our LAN interface, we start with an assigned prefix ID of 0, which marks the first /64 network available. We reserve a /60 prefix for
        KEA's subnet on this interface, so we count up 16x /64 networks via the reserved prefix range.

        LAN will now reserve the hexadecimal prefix IDs 0-F.

        ==================================  =======================================================================================================
        **Option**                          **Value**
        ==================================  =======================================================================================================
        IPv6 Configuration Type             ``Identity association``
        Parent interface                    ``WAN``
        Assign prefix ID                    ``0``
        Reserved prefix range               ``16``
        ==================================  =======================================================================================================

    .. tab:: OPT1

        In this example we want to reserve a /61 prefix, so our decimal reserved prefix range is 8.
        Since our LAN interface already reserves the hexadecimal prefix IDs 0-F, for OPT1 we start at the hexadecimal prefix ID 10.

        OPT1 will now reserve the hexadecimal prefix IDs 10-17.

        ==================================  =======================================================================================================
        **Option**                          **Value**
        ==================================  =======================================================================================================
        IPv6 Configuration Type             ``Identity association``
        Parent interface                    ``WAN``
        Assign prefix ID                    ``10``
        Reserved prefix range               ``8``
        ==================================  =======================================================================================================

    .. tab:: OPT2

        In this example we want to reserve a /62 prefix, so our decimal reserved prefix range is 4.
        Since our LAN interface reserves the hexadecimal prefix IDs 0-F, and our OPT1 interface the hexadecimal prefix IDs 10-17,
        for OPT1 we start at the hexadecimal prefix ID 18.

        OPT2 will now reserve the hexadecimal prefix IDs 18-1B.

        ==================================  =======================================================================================================
        **Option**                          **Value**
        ==================================  =======================================================================================================
        IPv6 Configuration Type             ``Identity association``
        Parent interface                    ``WAN``
        Assign prefix ID                    ``18``
        Reserved prefix range               ``4``
        ==================================  =======================================================================================================


.. Attention::

    If you change these ranges later or remove interfaces, ensure you also update the KEA configuration. If an interface is removed, also remove the dynamic subnet
    from KEA. If prefix ID ranges are changed, ensure the delegated length in a PD pool is updated with a new value that fits into that network.
    If not followed, KEA will emit log messages with details and may fail to start.


- Next, go to :menuselection:`Services -> Kea DHCP -> Kea DHCPv6` and configure the dynamic PD pool for LAN:

.. tabs::

    .. tab:: Settings

        ==================================  =======================================================================================================
        **Option**                          **Value**
        ==================================  =======================================================================================================
        **Service**
        Enabled                             ``X``

        **General settings**
        Interfaces                          ``LAN``
        Firewall rules                      ``X``
        ==================================  =======================================================================================================

    .. tab:: Subnets

        The subnet is automatically calculated. Since our example prefix ID range is from ``0-F``, the calculated subnet will be ``2001:db8:1234::/60``.
        With the delegated length of ``/62`` configured below, this subnet is automatically divided as follows:
            * The first block ``2001:db8:1234::/62`` is reserved for on-link use and hosts the ``IA_NA`` address pool in ``2001:db8:1234::/64``.
            * The remaining blocks ``2001:db8:1234:8::/61`` and ``2001:db8:1234:4::/62`` host the ``IA_PD`` pools, providing three /62 delegations.

        ==================================  =======================================================================================================
        **Option**                          **Value**
        ==================================  =======================================================================================================
        Interface                           ``LAN``
        Dynamic Prefix                      ``X``
        Auto collect option data            ``X`` (optional, if you also want to send a dynamic DNS server)
        ==================================  =======================================================================================================

    .. tab:: PD Pools

        The delegated length controls the size of the prefixes leased to other routers. With a delegated length of ``/62``,
        the first block ``2001:db8:1234::/62`` is reserved for on-link use. The remaining space is automatically represented by two generated PD pools:
            * ``2001:db8:1234:8::/61`` provides two /62 delegations.
            * ``2001:db8:1234:4::/62`` provides one /62 delegation.

        ==================================  =======================================================================================================
        **Option**                          **Value**
        ==================================  =======================================================================================================
        Subnet                              ``LAN``
        Delegated length                    ``62``
        ==================================  =======================================================================================================

        .. Note::

            By splitting your ISP provided prefix smartly, each of your internal networks can have dynamic prefix delegation ranges.
            For example, an allocated /57 with a delegated length of /60 reserves the first /60 for on-link use and provides seven /60 delegations.


After applying the configuration, clients will receive an ``IA_NA`` address (e.g., ``2001:db8:1234::1000/128``) and an ``IA_PD`` prefix (e.g., ``2001:db8:1234:8::/62``).


.. Attention::

    Using HA in combination with dynamic prefix delegation is not recommended. When using a DHCPv6 provided ISP prefix, both HA peers would likely get different prefixes from the ISP,
    which would cause problems with the HA setup since the KEA configurations would differ between peers. For an HA setup, using a static IPv6 prefix is a **requirement** to ensure a single
    routing identity.


-------------------------
Leases DHCPv4/v6
-------------------------

This page offers an overview of the (non static) leases being offered by KEA DHCPv4/v6.

.. Tip:: There are action buttons to quickly register and find reservations.


==============
Configure CARP
==============

.. contents::
   :local:
   :depth: 4

--------
Overview
--------

One of the more powerful features of OPNsense is to set-up a redundant
firewall with automatic fail-over option. This chapter describes step by
step how to create a set-up based on two networks. The 192.168.1.0/24
will be used for the internal network and 172.18.0.0/24 will be used to
route our traffic to the internet.

.. image:: ./images/900px-Carp_setup_example.png
  :width: 100%

When using CARP ( `FreeBSD handbook on CARP <https://www.freebsd.org/doc/handbook/carp.html>`__ ), all
fail-safe interfaces should have a dedicated IP address which will be
combined with one shared virtual IP address to communicate to both
networks. In the picture above the dashed lines are used to mark the
virtual addresses.

-----------
Terminology
-----------

There is some terminology involved in setting up a CARP cluster, which
we will explain briefly first:

.. rubric:: CARP
    :name: carp

Common Address Redundancy Protocol uses IP protocol 112, is derived from
OpenBSD and uses multicast packets to signal its neighbours about its
status. Always make sure that each interface can receive CARP packets.
Every virtual interface must have a unique Virtual Host ID (vhid), which
is shared across the physical machines. To determine which physical
machine has a higher priority, the advertised skew is used. A lower skew
means a higher score. (our master firewall uses 0).


.. rubric:: pfSync
    :name: pfsync

Together with CARP, we can use pfSync to replicate our firewalls state.
When failing over you need to make sure both machines know about all
connections to make the migration seamless. It's highly advisable to use
a dedicated interface for pfSync packets between the hosts, both for
security reasons (state injection) as for performance.

.. Warning::
    When using different network drivers on both machines, like running a HA 
    setup with one physical machine as master and a virtual machine as slave, 
    states can not be synced as interface names differ. The only workaround
    would be to set up a LAGG.

.. rubric:: XMLRPC sync
    :name: xmlrpc-sync

OPNsense includes a mechanism to keep the configuration of the backup
server in sync with the master. This mechanism is called XMLRPC sync and
can be found under :menuselection:`System --> High Availability --> Settings`.

-----------------------------------------
Configuring CARP for IPv4
-----------------------------------------


Setup interfaces & basic firewall rules
-----------------------------------------

.. Warning::
    Make sure the interface assignments on both systems are identical!
    Via :menuselection:`Interfaces --> Overview` you can check if e.g. DMZ is opt1 on
    both machines. When the assignments differ you will have mixed
    Master and Backup IPs on both machines.

Our example uses three interfaces, which all have a rather basic setup.

.. rubric:: Master
    :name: master


Go to interfaces, make sure you have all three interfaces assigned and
setup the following addresses and subnets:

+-----------------------+
| LAN 192.168.1.10/24   |
+-----------------------+
| WAN 172.18.0.101/24   |
+-----------------------+
| PFSYNC 10.0.0.1       |
+-----------------------+

Next we need to make sure the appropriate protocols can be used on the
different interfaces, go to :menuselection:`Firewall --> Rules` and make sure both LAN and
WAN accept at least CARP packets (see protocol selection). Because we're
connecting both firewalls using a direct cable connection, we will add a
single rule to accept all traffic on all protocols for that specific
interface. Another option is to only accept traffic to the GUI port and
pfSync protocol.

.. rubric:: Backup
    :name: backup

The backup server needs its own dedicated addresses, we will use these:

+----------+-------------------+
| LAN      | 192.168.1.20/24   |
+----------+-------------------+
| WAN      | 172.18.0.102/24   |
+----------+-------------------+
| PFSYNC   | 10.0.0.2          |
+----------+-------------------+

.. Note::
    Per default the dropdown menu for subnet mask only fits for IPv4
    addresses (up to 32). If you want to add an IPv6 CARP address,
    write your IPv6 address and the dropdown list will auto-update  
    to 128. :ref:`Configuring CARP with IPv6 <configuring-carp-with-ipv6>`
    
Because we are going to synchronize firewall settings between both
hosts, we only need to make sure that the pfSync interface can accept
data from the master for the initial setup. Use the same rule as used
for the master on this interface.


Setup Virtual IPs
-----------------

On the master node we are going to setup our Virtual IP addresses, which
will also be added to the backup node with a higher skew after synchronisation. 
Go to :menuselection:`Interfaces --> Virtual IPs` and add a new one with the following
characteristics:

+-------------------------+------------------------------------+
| Type                    | Carp                               |
+-------------------------+------------------------------------+
| Interface               | WAN                                |
+-------------------------+------------------------------------+
| IP addresses            | 172.18.0.100 / 24                  |
+-------------------------+------------------------------------+
| Virtual password        | opnsense (the example uses this)   |
+-------------------------+------------------------------------+
| VHID Group              | 1                                  |
+-------------------------+------------------------------------+
| Advertising Frequency   | Base 1 / Skew 0                    |
+-------------------------+------------------------------------+
| Description             | VIP WAN                            |
+-------------------------+------------------------------------+

And another using the following:

+-------------------------+------------------------------------+
| Type                    | Carp                               |
+-------------------------+------------------------------------+
| Interface               | LAN                                |
+-------------------------+------------------------------------+
| IP addresses            | 192.168.1.1 / 24                   |
+-------------------------+------------------------------------+
| Virtual password        | opnsense (the example uses this)   |
+-------------------------+------------------------------------+
| VHID Group              | 3                                  |
+-------------------------+------------------------------------+
| Advertising Frequency   | Base 1 / Skew 0                    |
+-------------------------+------------------------------------+
| Description             | VIP LAN                            |
+-------------------------+------------------------------------+

.. Note::
    Use the same subnet mask for each IPv4 CARP VIP as for its parent interface.
    In this example, both IPv4 VIPs use ``/24``.


Setup Source NAT
------------------

When traffic is going out of the firewall it should also use the virtual
IP address on the WAN interface to make seamless transitions possible. The 
default NAT configuration is for OPNsense is to use Automatic Source NAT
rule generation using the WAN interface's IP address for outgoing connections. 
This will not allow seamless transitions and needs to be changed to the WAN 
VIP.

Go to :menuselection:`Firewall --> NAT --> Source NAT (Outbound)`. Choose manual Source
NAT rule generation. On this page create the a rule originating from the
192.168.1.0/24 network to use the CARP virtual interface (172.18.0.100).
The rule should contain the following:

+-------------------------+------------------------------------+
| Interface               | WAN                                |
+-------------------------+------------------------------------+
| Source address          | LAN net (192.168.1.0/24)           |
+-------------------------+------------------------------------+
| Translation / target    | 172.18.0.100 (CARP virtual IP)     |
+-------------------------+------------------------------------+


Set up pfsync and XMLRPC synchronization
----------------------------------------

On both firewalls, go to :menuselection:`System --> High Availability --> Settings`.

.. list-table:: pfsync on both firewalls
   :header-rows: 1

   * - Setting
     - Master
     - Backup
   * - Synchronize all states via
     - ``PFSYNC``
     - ``PFSYNC``
   * - Synchronize Peer IP
     - ``10.0.0.2`` (backup PFSYNC address)
     - ``10.0.0.1`` (master PFSYNC address)
   * - Sync compatibility
     - Default for this example
     - Same value as the master

.. list-table:: XMLRPC synchronization on the master
   :header-rows: 1

   * - Setting
     - Value
   * - Synchronize Config
     - ``10.0.0.2`` (backup PFSYNC address)
   * - Remote System Username
     - Username for the backup firewall's web interface
   * - Remote System Password
     - Password for that account
   * - Services under Services to synchronize (XMLRPC Sync)
     - ``Firewall Rules``, ``NAT``, and ``Virtual IPs``

Leave the XMLRPC synchronization settings empty on the backup.

Click **Apply** on both firewalls. On the master, open
:menuselection:`System --> High Availability --> Status` and click
**Synchronize and reconfigure all** to apply the selected configuration on the backup.


(Optional) Set up DHCPv4
------------------------

If your firewalls provide DHCPv4 for the LAN, follow the subsection for your
DHCP server. Kea synchronizes leases between the two firewalls. With Dnsmasq,
each firewall manages leases from its own address pool.

Both DHCPv4 setups must advertise the LAN CARP VIP (``192.168.1.1``) as the default
gateway. Use the same VIP for DNS if both firewalls provide DNS for the LAN.

Kea
^^^

Follow the :ref:`Kea DHCPv4 high-availability example <kea-dhcpv4-ha>` and use
the values below on the master.

.. list-table:: Kea DHCPv4 LAN subnet
   :header-rows: 1

   * - Setting
     - Value
   * - Auto collect option data
     - Unchecked
   * - Routers (gateway)
     - ``192.168.1.1``
   * - DNS servers
     - ``192.168.1.1`` if both firewalls provide DNS

.. list-table:: Kea DHCPv4 HA peers
   :header-rows: 1

   * - Setting
     - Primary peer
     - Standby peer
   * - Url
     - ``http://192.168.1.10:8001/``
     - ``http://192.168.1.20:8001/``

Dnsmasq
^^^^^^^

Follow the :ref:`Dnsmasq DHCPv4 split-pool example <dnsmasq-dhcpv4-ha>`. Use
non-overlapping ranges like the ones below and set the same gateway and DNS
options on both firewalls.

On both firewalls, enable :guilabel:`Disable HA sync` under
:menuselection:`Services --> Dnsmasq DNS & DHCP --> General` to preserve each
firewall's DHCP reply delay. Enable it on each split-pool range as shown below
to preserve the separate address pools.

.. list-table:: Dnsmasq DHCPv4 LAN ranges and options
   :header-rows: 1

   * - Setting
     - Master
     - Backup
   * - Start address
     - ``192.168.1.100``
     - ``192.168.1.200``
   * - End address
     - ``192.168.1.199``
     - ``192.168.1.220``
   * - Disable HA sync (on the range)
     - Checked
     - Checked
   * - ``router [3]``
     - ``192.168.1.1``
     - ``192.168.1.1``
   * - ``dns-server [6]``
     - ``192.168.1.1`` if both firewalls provide DNS
     - Same value as the master

Synchronize DHCPv4 configuration
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

On the master, go to :menuselection:`System --> High Availability --> Settings`,
add Kea DHCP or Dnsmasq DNS/DHCP to the XMLRPC Services list, and click Apply.
Then go to :menuselection:`System --> High Availability --> Status` and click
Synchronize and reconfigure all.


Testing setup
-------------

On both firewalls, go to :menuselection:`Interfaces --> Virtual IPs --> Status`.
Check that the master shows ``MASTER`` and the backup shows ``BACKUP`` for the
LAN and WAN VIPs.

From a LAN client, open an SSH connection through the firewalls. Go to
:menuselection:`Firewall --> Diagnostics --> States` on both firewalls and
confirm that the connection appears in both state tables. On the master, return
to :menuselection:`Interfaces --> Virtual IPs --> Status` and click
**Enter Persistent CARP Maintenance Mode**. Verify that the backup takes over
the VIPs and that the SSH session stays connected. Click
**Leave Persistent CARP Maintenance Mode** on the master when the test is complete.


Adding multiple CARP IPs
------------------------

If your provider offers you a subnet of public IP addresses and you 
want to expose them for NAT or different services running on your 
Firewall, you will also have to add them to your HA setup. 
Since adding a VHID for every IP would make the CARP traffic very noisy,
you can also add a new IP Alias and choose the correct VHID where the
first CARP IP is configured. See `CARP Virtual IP type <../firewall_vip.html#carp>`__ for more information
on the concept.

.. Note::
   IP Aliases are not synchronized to the backup firewall during a configuration sync,
   be sure to also add it to your second machine when setting up CARP.

.. Attention::
    Adding an IP alias with a VHID attached to a running CARP system requires some consideration. Since adding a new IP Alias
    to an existing VHID on a single machine will invalidate the VHID hash for both sides, both machines will
    react by switching to the master state, triggering a split-brain scenario. To avoid this, CARP must
    explicitly be disabled on one of the machines before adding the new IP Alias.
    For an exact procedure, refer to `the example <carp.html#example-adding-a-virtual-ip-to-an-active-vhid-group>`__


Example: Updating a CARP HA Cluster
-----------------------------------

Running a redundant Active/Passive cluster leads to the expectation to have zero 
downtime. To keep the downtime at a minimum when running updates just follow
these steps:

- Update your secondary unit and wait until it is online again
- On your primary unit go to :menuselection:`Interfaces --> Virtual IPs --> Status` and click **Enter Persistent CARP Maintenance Mode**
- You secondary unit is now *MASTER*, check if all services like DHCP, VPN, NAT are working correctly
- If you ensured the update was fine, update your primary unit and hit **Leave Persistent CARP Maintenance Mode**

With these steps you will not lose too many packets and your existing connection will be transferred as well.
Also note that entering persistent mode survives a reboot.


Example: Adding a virtual IP to an active VHID group
----------------------------------------------------

- On either the primary or secondary unit, go to :menuselection:`Interfaces --> Virtual IPs --> Status`,
  click on **Disable CARP** (not maintenance mode). When disabling it on the master, the backup should take over.
- Add the virtual IP alias to the machine where CARP is disabled and apply the settings.
- While keeping CARP disabled on this machine, add the same IP alias to the other machine and apply. This may interrupt
  traffic briefly at worst, but this is acceptable in a failover scenario.
- Double-check that the VIP configuration is identical on both machines.
- Re-enable CARP on the previous machine. Normal operation should resume.

.. _configuring-carp-with-ipv6:


--------------------------
Configuring CARP for IPv6
--------------------------

.. Warning:: 
    Please read all the above steps before attempting to configure IPv6 CARP VIPs. This section is complementry. Some important details are omitted for a more focused approach.

.. Note::
    * An example ISP provided you the following:
    * IPv6 network: ``2001:db8:1234::/48``
    * Transfer network: ``2001:db8:1234::/64``
    * Upstream gateway: ``2001:db8:1234::/64``
    * Static route: ``2001:db8:1234::/48`` next hop ``2001:db8:1234::7/64``
    
.. Note::
    * Firewall rules have to permit *Protocol: CARP* with *TCP/IP Version: IPv6* on all interfaces with CARP IPv6 VIPs.
    
.. rubric:: Master
    :name: master-ipv6

Go to interfaces, make sure you have these interfaces assigned and setup the following addresses and subnets:
    
+-----+---------------------------+
| WAN | ``2001:db8:1234::1/64``   |
+-----+---------------------------+
| LAN | ``2001:db8:1234:1::1/64`` |
+-----+---------------------------+

.. rubric:: Backup
    :name: backup-ipv6

The backup server needs its own dedicated addresses, we will use these:

+-----+---------------------------+
| WAN | ``2001:db8:1234::2/64``   |
+-----+---------------------------+
| LAN | ``2001:db8:1234:1::2/64`` |
+-----+---------------------------+


Setup Virtual IPv6 Global Unicast Address
-----------------------------------------

On the master node we are going to setup our Virtual IPv6 global unicast address, which
will also be added to the backup node with a higher skew after synchronisation. 
Go to :menuselection:`Interfaces --> Virtual IPs` and add a new one with the following
characteristics:

+-------------------------+------------------------------------+
| Type                    | Carp                               |
+-------------------------+------------------------------------+
| Interface               | WAN                                |
+-------------------------+------------------------------------+
| IP addresses            | ``2001:db8:1234::7/64``            |
+-------------------------+------------------------------------+
| Virtual password        | opnsense (the example uses this)   |
+-------------------------+------------------------------------+
| VHID Group              | 2                                  |
+-------------------------+------------------------------------+
| Advertising Frequency   | Base 1 / Skew 0                    |
+-------------------------+------------------------------------+
| Description             | VIP WAN IPv6                       |
+-------------------------+------------------------------------+

.. Tip::
    ``2001:db8:1234::7/64`` should be the IP where the static route of your provider points to.
.. Warning::
    Use a free VHID Group for each additional CARP VIP. Don't use the same VHID Group twice.


Setup Virtual IPv6 Link Local Address
-------------------------------------

On the master node we are going to setup our Virtual IPv6 link local address, which
will also be added to the backup node with a higher skew after synchronisation. 
Go to :menuselection:`Interfaces --> Virtual IPs` and add a new one with the following
characteristics:

+-------------------------+------------------------------------+
| Type                    | Carp                               |
+-------------------------+------------------------------------+
| Interface               | LAN                                |
+-------------------------+------------------------------------+
| IP addresses            | ``fe80::/64``                      |
+-------------------------+------------------------------------+
| Virtual password        | opnsense (the example uses this)   |
+-------------------------+------------------------------------+
| VHID Group              | 4                                  |
+-------------------------+------------------------------------+
| Advertising Frequency   | Base 1 / Skew 0                    |
+-------------------------+------------------------------------+
| Description             | VIP LAN IPv6                       |
+-------------------------+------------------------------------+

.. Warning::
    * All IPv6 CARP VIPs on LAN interfaces should be ``/64`` Link Local Addresses.
    * Don't use Global Unicast Addresses, many devices ignore them as IPv6 Gateway.


Setup Router Advertisements
---------------------------

After synchronizing the IPv6 CARP VIPs, go to
:menuselection:`Services --> Router Advertisements` on the master. If Dnsmasq
currently sends router advertisements on LAN, disable those advertisements on
both firewalls before enabling radvd. See :doc:`/manual/dnsmasq` for its RA controls.

* If a WAN entry exists, disable it.
* Add or edit the LAN entry, select **LAN** as the **Interface**, and check
  **Enabled**. Set **Mode** to **Unmanaged** for SLAAC, or choose the
  :ref:`mode <radvd-mode>` that matches your DHCPv6 setup.
* In the LAN entry, turn on **advanced mode** and enter ``fe80::`` in
  **Source Address**. Use the LAN CARP link-local address without the ``/64``
  prefix length or an interface zone suffix. Save the entry and click **Apply**.

On the master, go to :menuselection:`System --> High Availability --> Settings`,
add Router Advertisements to the XMLRPC Services list, and click Apply.
Then go to :menuselection:`System --> High Availability --> Status` and click
Synchronize and reconfigure all.

Check that IPv6 clients use the LAN CARP link-local address as their default
router.


---------------------------------------------
Troubleshooting
---------------------------------------------

This section aims to highlight common problems and pitfalls associated with a CARP setup.

Since CARP troubleshooting can be quite advanced, WebGUI and shell commands are both specified for completeness.

General
-------

CARP events are logged in the kernel message buffer. They can be inspected using either:

.. tabs::

    .. group-tab:: WebGUI

        :menuselection:`System --> Log Files --> General`

        Search for ``kernel`` and ``carp``

    .. group-tab:: Shell (advanced)

        .. code-block:: sh

            dmesg


CARP advertisement packets can be captured and inspected using either:

.. tabs::

    .. group-tab:: WebGUI

        :menuselection:`Interfaces --> Diagnostics --> Packet Capture`

        +-------------------------+------------------------------------+
        | Interface               | Select relevant interfaces         |
        +-------------------------+------------------------------------+
        | Protocol                | CARP                               |
        +-------------------------+------------------------------------+

    .. group-tab:: Shell (advanced)

        .. code-block:: sh

            tcpdump -ni <interface> -t vrrp -T carp


CARP logging verbosity can be increased using either:

.. tabs::

    .. group-tab:: WebGUI

        :menuselection:`System --> Settings --> Tunables`

        +-------------------------+------------------------------------+
        | Tunable                 | net.inet.carp.log                  |
        +-------------------------+------------------------------------+
        | Value                   | 2                                  |
        +-------------------------+------------------------------------+

    .. group-tab:: Shell (advanced)

        .. code-block:: sh

            sysctl net.inet.carp.log=2


        .. Note:: This is not reboot persistent.


Backup node cannot reach internet
---------------------------------

This issue usually occurs when an administrator is trying to update the machine while in backup mode,
and while traffic from the LAN can reach the internet, the machine itself cannot. This is usually caused by a misconfigured Source NAT rule.
If the source network of the rule is set to 'any', traffic originating from the firewall itself going to the internet is also translated
to the CARP VIP, meaning the return traffic is sent to the master firewall, which ignores the traffic as the packets are out of state.

The solution is to adjust the Source NAT rule so that it only accepts traffic from the relevant source network, which is often any RFC1918 address.


Split-brain
-----------

In certain rare occasions, both the master and backup node may show a "master" state assumed in the virtual IP status overview for one or more VIPs.
In general, there may be multiple reasons this is happening:

- The advertisement packets contain a hash that does not match up with what the other node expects. This is caused by misconfigured virtual IPs.
  See `CARP Virtual IP type <../firewall_vip.html#carp>`__ for more information. This situation is logged to the system log if the verbosity has been increased.

This is solved by making sure that all of the CARP VIPs and IP aliases belonging to the same VHID are exactly the same, including missing IP addresses.

- Advertisement packets get lost en-route to the other node. This can happen due to network issues or misconfigured routing.

While CARP is meant to act on link state changes or general failures, it does not detect whether the advertisement packets reach the other node.
Since CARP is configured on a per-interface basis, a backup node may see advertisement packets on one interface from the master, but fail to see them
on another. In this case the backup node cannot switch all interfaces in unison to the master state.

To troubleshoot this, you can inspect the CARP traffic on the backup node using tcpdump.

In the default case of multicast, one should be able to see the source IP address of the master node in the advertisement packets. If instead the backup
source IP address is shown, it indicates the CARP traffic is not reaching the backup node. One can rule out multicast issues by switching to
unicast in the Virtual IP settings.

- Preemption is disabled in :menuselection:`System --> High Availability --> Settings`. Unless you know what you are doing,
  preemption should always be enabled unless you're running a routing-only platform.


Interface errors
----------------

Starting from OPNsense Community Edition 25.1.4 or Business Edition 25.4, the system default to failover if interface errors occur
has been disabled. If you're on an older version or if you have this configured explicitly through the tunables (:code:`net.inet.carp.senderr_demotion_factor=240`),
CARP may demote a machine if the system detects interface errors.

In this scenario, if CARP cannot send out an advertisement packet on a particular interface due to an interface error, the CARP system will demote itself,
hoping the backup node will take over. On the OPNsense side, this is indicated in the Virtual IP Status page by a message showing "CARP has detected a problem ...".

If this happens, an event is logged in the general system log and show the reason for the failure, for instance, `send error 55`. If the backup firewall
takes over, the master node will cease sending its advertisement packets, thereby also eliminating its ability to see whether communication has
been restored. In such a scenario, the demotion will remain the same until rebooted or until manually reset by an administrator.

To reset the current carp demotion you can use either:

.. tabs::

    .. group-tab:: WebGUI

        :menuselection:`Interfaces --> Virtual IPs --> Status`

        Press `Enter Persistent CARP Maintenance Mode` twice to enter and exit it, this will reset the current demotion to 0.

    .. group-tab:: Shell (advanced)

        .. code-block:: sh

            sysctl net.inet.carp.demotion=<signed demotion factor>


        `<X>` is the signed demotion factor. E.g., if the current demotion is `240`, one should use `-240`.
        If the current demotion is `-480`, one should use `+480`.

        .. Note::

            After applying this command, CARP will start sending out advertisement packets again, thereby ambiguously detecting that communication has been restored,
            and will therefore subtract the old demotion factor again. An administrator should correct this a second time to reset the value to 0.


---------------------------------------------
Known Limitations
---------------------------------------------

In some infrastructures, CARP can behave in unexpected ways. In this section, we will document some of the limitations
and experiences collected over time. Please take these into careful consideration if you plan a CARP setup.

These limitations can arise from vendor-specific implementations, network infrastructure design oversights, or configuration errors.


Switch Infrastructure
---------------------------------------------

When designing a high-availability CARP setup, the underlying switch infrastructure plays a critical role in ensuring proper failover and performance.
Both firewall nodes should ideally reside in the same Layer 2 broadcast domain and preferably within a unified switching fabric.

.. Attention::

    Mismatched or isolated switch configurations can lead to issues with MAC address learning, increased Layer 2 flooding, and unstable connectivity during failover events.


While CARP traditionally uses multicast to communicate between peers, unicast CARP is also supported. This mode can be useful in networks where multicast is restricted or where
broadcast domains span routed segments. However, unicast CARP requires manual configuration of peer IP addresses and is more sensitive to asymmetric routing and latency.
For most environments, multicast remains the recommended default due to its general resilience.

.. Attention::

    In cloud environments or virtualized infrastructures where the switching layer is abstracted or beyond your control, deploying a reliable CARP-based high availability setup can be challenging.
    These platforms often impose restrictions on multicast traffic, MAC address failover, or gratuitous ARP behavior — all of which are essential for proper CARP operation.
    Without explicit support for Layer 2 HA mechanisms, failover may be delayed, unreliable, or entirely unsupported.


Switch Configuration
---------------------------------------------

This section covers issues that can be solved by tweaking the running configuration of switches.


IGMP Snooping
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

This feature allows switches to manage multicast traffic more efficiently by tracking IGMP group memberships.
However, if no IGMP querier is present, or if snooping is misconfigured, multicast CARP (Protocol 112) traffic may be blocked or unpredictably flooded.


MAC and Port Security Features
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Features like port security, sticky MAC, or MAC learning limits can interfere with virtual MACs used by CARP.
Such restrictions may prevent proper MAC failover, leading to connection drops or unreachable nodes.


MAC Flapping Detection
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Switches that monitor for rapid MAC address changes may misinterpret CARP activity as a loop or attack.
This can lead to port shutdowns or error-disable states during failover events.


Storm Control / Rate Limiting
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Limits on broadcast or multicast traffic can interfere with CARP advertisements, causing delayed failover or state flapping.
Ensure CARP traffic is not unintentionally dropped or throttled by storm control policies on switch ports.

Stacking
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Enterprise switch vendors — such as Juniper (Virtual Chassis), Arista (MLAG), Cisco (StackWise Virtual) and Extreme Networks (XOS MLAG) — can require that both cluster members are connected within the same switching fabric or Layer 2 control plane.

Otherwise, the CAM table of connected switches might not be updated with the correct CARP MAC addresses (``00:00:5e:00:01:xx``).

In these setups, CARP will operate correctly only if:

- The virtual MAC address is consistently recognized across all uplinks
- Gratuitous ARP (for IPv4) or unsolicited Neighbor Advertisements (for IPv6) are correctly propagated

.. Attention::

    If nodes are connected through separate, non-coordinated switches without MLAG or stacking, you risk:

    - Split-brain failover behavior
    - MAC flapping warnings on switches
    - ARP cache desynchronization on downstream devices
    - Duplicate ICMP or ARP replies
    - High Layer 2 broadcast traffic (flooding)
    - Sluggish or unreliable failover transitions


For reliable CARP failover, both firewalls must not only share the same VLAN (Layer 2 broadcast domain), but must also be connected to the same physical switching fabric.

- Use a single switch, or
- A stacked switch configuration (e.g., Cisco StackWise Virtual, Juniper VC), or
- An MLAG-capable fabric (e.g., Arista MLAG, Extreme XOS MLAG)

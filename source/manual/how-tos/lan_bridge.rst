============================
LAN Bridge
============================

.. contents:: Index


Introduction
============================

A numbered bridge can be used to connect multiple LAN ports to the same subnet.
The firewall bridges the same layer 2 broadcast domain across these ports and uses
the bridge interface as the gateway for connected clients.

The bridge interface has an IP address and can be used for services like DHCP, DNS and
router advertisements. The member interfaces only forward traffic and have no IP addresses.

For an unnumbered bridge, see :doc:`transparent_bridge`.


Requirements
----------------------------

Our example appliance has a working WAN and LAN configuration, with at least one unused port
that can be added to the bridge. Bridging uses the CPU to forward traffic between ports.
For larger networks or high traffic between clients, use an external switch.

.. Attention::

   You need physical access to the appliance or a separate management interface.
   When the LAN assignment is moved to the bridge, you will lose access through the original
   LAN port until you move the cable to a bridge member port.


Configuration
============================

Our example appliance has 3 available network ports:

- igc0: WAN
- igc1: LAN, which will become a bridge member
- igc2: Unused port, which will become the first bridge member

The existing LAN assignment will be moved to the bridge. This keeps the LAN address,
firewall rules and service configuration associated with LAN.


1. Assign member interfaces
---------------------------------------

- Go to :menuselection:`Interfaces --> Assignments` and click **+**. In the dialog:

   - Select the unused port (e.g. igc2) as the **Device** and set the description to `OPT1`
   - Select **Enabled**
   - Set `IPv4 Configuration Type` and `IPv6 Configuration Type` to ``None``
   - Disable `Block private networks` and `Block bogon networks`

- Click **Save**, then **Apply**.

Repeat this step for any other unused ports that should be added to the bridge.
Keep the existing LAN assignment on igc1 for now.


2. Change system tuneables
----------------------------

Here we change that the firewall rules should match on the bridge, instead of the bridge members.

- Go to :menuselection:`System --> Settings --> System Tuneables` and set:

   - ``net.link.bridge.pfil_bridge`` - ``1``
   - ``net.link.bridge.pfil_member`` - ``0``

Add a new entry if a tuneable does not exist yet, then apply the changes.


3. Create the bridge
----------------------------

- Go to :menuselection:`Interfaces --> Devices --> Bridge`:

   - Add a new bridge and select OPT1 and any other interfaces assigned in step 1 as `Member interfaces`
   - Set the description to `LAN Bridge`
   - Select `Enable link-local address` if IPv6 services will be used on the bridge

- Click **Save**, then **Apply**.

.. Tip::

   IPv6 services that originate from the numbered bridge need a link-local address on the bridge itself.
   Select `Enable link-local address`, especially when using router advertisements (RA) or DHCPv6.
   Configuring an IPv6 address on the LAN assignment does not replace this option.


4. Move LAN to the bridge
---------------------------------------

- Go to :menuselection:`Interfaces --> Assignments` and edit LAN:

   - Select the new bridge (e.g. bridge0) as the **Device**
   - Keep the existing LAN address and configuration

- Click **Save**, then **Apply**.

Move your LAN cable from igc1 to igc2, or another port added to the bridge in step 3.
Wait for the connection to come back up, then reconnect to the WebGUI using the existing LAN address.


5. Add the original LAN port
---------------------------------------

- Go to :menuselection:`Interfaces --> Assignments` and click **+**. In the dialog:

   - Select the original LAN port (igc1) as the **Device** and set the description to `OPT2`
   - Select **Enabled**
   - Set `IPv4 Configuration Type` and `IPv6 Configuration Type` to ``None``
   - Disable `Block private networks` and `Block bogon networks`

- Click **Save**, then **Apply**.

- Go to :menuselection:`Interfaces --> Devices --> Bridge` and edit the bridge:

   - Add OPT2 to `Member interfaces`, keeping the existing members selected

- Click **Save**, then **Apply**.

.. Attention::

   Only the bridge should have IP addresses. Keep both configuration types set to ``None``
   on all member interfaces, and bind services to LAN rather than the individual members.


6. Check firewall rules and services
---------------------------------------

- Go to :menuselection:`Firewall --> Rules` and select LAN:

   - Check that the rules allow the required client traffic and access to the WebGUI

- Check that any DHCP, DNS and IPv6 services used on LAN are listening on the bridge.
  Apply their configuration again if needed after changing the LAN device.
- Connect a client to each bridge member port and verify that it can obtain an address,
  reach the LAN address of the firewall and access the internet.
- If IPv6 is used, also verify that clients receive router advertisements and any DHCPv6
  configuration provided by the firewall.

.. Attention::

   Avoid connecting multiple bridge member ports to the same switch or otherwise creating a network loop.
   If redundant connections are needed, configure spanning tree on the bridge and connected switches.

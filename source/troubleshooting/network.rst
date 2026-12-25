====================================
Network
====================================


---------------------------------
Netmap (IPS, Sensei, ...)
---------------------------------

**General**

Netmap is a technology which enables fast packet processing while minimizing overhead, there are however some pitfalls
which may turn your network interface unreachable.

Before using this technology, always make sure you have access via another interface (or console) to your firewall
in case connectivity is dropped.

In order for netmap to function properly it is imperative that all sorts of driver / hardware  acceleration is disabled
(:menuselection:`Interfaces -> Settings`), this include :code:`VLAN Hardware Filtering` as well (which wasn't disabled pre 20.7).

Some drivers have may have additional tunables, which enable hardware acceleration, make sure to disable them as well
(.e.g intel ixl has :code:`hw.ixl.enable_head_writeback`, which we disable by default)

Below you will find a list of tunables which are know to be (partial) incompatible with netmap.

=========================================== =================================================================================
Tunable                                     Description
=========================================== =================================================================================
hw.ixl.enable_head_writeback                Intel :code:`ixl(4)` tunable for increased tx performance,
                                            OPNsense standard value is disabled.
dev.ax.<interface number>.sph_enable        AMD tunable to split header and payload into a separate buffer respectively,
                                            Netmap requires a uniform view of a packet. Disabled by default
                                            on OPNsense.
=========================================== =================================================================================

**Decoupling Netmap from an application**

It can be useful to split the functionality of Netmap and the application using it in order to determine whether it's
Netmap or the application at fault for connectivity issues. To aid in this, Netmap's :code:`bridge` utility has been
added to our pkg repository for easy installation and use. To avoid ambiguity, it has been renamed to :code:`netmap-bridge`.

You can install it by running :code:`pkg install netmap-bridge` (:code:`man netmap-bridge`).

:code:`netmap-bridge` provides a L2 software bridge between two interfaces, but can also be used to bridge an interface
and the host network stack like Suricata does. To replicate the behaviour of Suricata without actually running Suricata, run
:code:`netmap-bridge -i netmap:igb1`. Replace the interface as appropriate. While it is running, pass traffic as normal to 
determine if an original issue persists.

.. _usb_network_adapters:

---------------------------------
USB network adapters
---------------------------------

Adapters with the ASIX AX88179A chip have been reported to lose their link or stop passing traffic with the default
:code:`axge` driver, see `FreeBSD bug 267514 <https://bugs.freebsd.org/bugzilla/show_bug.cgi?id=267514>`__. As a
workaround, you can make the generic :code:`cdce` driver attach instead. This may not help in every case, and throughput
can be lower: one user in the bug report measured about 195 Mbit/s with :code:`cdce`.

**Check the adapter**

Run :code:`usbconfig` to find the adapter's :code:`ugenX.Y` name, then
:code:`usbconfig -d ugenX.Y dump_device_desc`. Only continue if it shows all of the following. The older AX88179 has the
same USB ID, but only one configuration.

* :code:`idVendor` is :code:`0x0b95` and :code:`idProduct` is :code:`0x1790`
* :code:`bcdDevice` is :code:`0x0200`
* :code:`bNumConfigurations` is greater than 1

**Add the tunable**

Make sure you have another way to reach the firewall (or console access), then go to
:menuselection:`System --> Settings --> Tunables`, add the tunable below and reboot.

================== ====================================================
Tunable            Value
================== ====================================================
hw.usb.quirk.0     0x0b95 0x1790 0x0200 0x0200 UQ_CFG_INDEX_1
================== ====================================================

FreeBSD reads these entries in order, starting at 0, and stops at the first missing number. If
:code:`kenv | grep hw.usb.quirk` already lists entries, use the next number in the sequence.

**Confirm the result**

After the reboot, :code:`usbconfig -d ugenX.Y show_ifdrv` should list :code:`cdce` instead of :code:`axge` (the
:code:`ugenX.Y` name may have changed). To undo the change, remove the tunable and reboot.

.. _errno:

---------------------------------
Common error codes
---------------------------------

Any piece of software that uses system calls to communicate over sockets use the standard interface 
`errno.h <https://github.com/opnsense/src/blob/master/sys/sys/errno.h>`__ (:code:`man errno`). If an error
is logged, a return code is associated to a specific reason of failure. Some common ones are explained below:

======  ==================== =================================================================================
XX      Name                 Description
======  ==================== =================================================================================
55      ENOBUFS              No buffer space available. An operation on a socket or pipe was not performed
                             because the system lacked sufficient buffer space or because a queue was full.
                             **Check connectivity from the machine itself using** :code:`ping`, most common
                             mistakes are misconfigured routes, interface issues (disconnected) and
                             policy based routing issues forcing traffic to the wrong target
                             (using :code:`reply-to`)
64      EHOSTDOWN            Host is down. A socket operation failed because the destination host was down.
                             **Expecting an (layer 2) ARP response but none was returned, often misconfigured
                             subnets or hosts are actually not accessible over L2**
65      EHOSTUNREACH         No route to host. A socket operation was attempted to an unreachable host
                             **The routing table is a good place to look**
                             (:menuselection:`System --> Routes --> Status`)
======  ==================== =================================================================================

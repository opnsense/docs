=================================
Creating Models / Field types
=================================

OPNsense comes with a collection of standard field types, which can be used to perform standard field type validations.
These field types can be found in `/usr/local/opnsense/mvc/app/models/OPNsense/Base/FieldTypes/ <https://github.com/opnsense/core/tree/master/src/opnsense/mvc/app/models/OPNsense/Base/FieldTypes>`__
and usually descend from the `BaseField` type.

This paragraph aims to provide an overview of the types included by default and their use.


.. Tip::

    When using lists, the :code:`Multiple` (Y/N) keyword defines if there may be more than one item selected at a time.

.. Tip::

    The xml keyword :code:`Required` can be used to mark a field as being required.


The **Default** column describes the value used when a parameter is omitted from the model XML.
An empty cell means no value is configured (an empty string, :code:`null`, or an empty structure, as applicable).
Validation messages are shown in English before translation; :code:`%s` is replaced with the invalid value where supported.
The :code:`default` parameter sets the initial field value and is separate from the defaults of the other parameters.

All field types inherit the following parameters from :code:`BaseField`, unless their implementation overrides the behavior:

.. csv-table:: Common parameters
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Validation failed.", "Error message on validation failure; most field types override this message as listed below"
   "ChangeCase", ":code:`UPPER`, :code:`LOWER`", "", "Convert character case when saving, where the field implementation applies case conversion"
   "Constraints", ":code:`xml`", "", "Additional validation rules; see :doc:`models_constraints`"

:code:`BaseField` and :code:`BaseListField` are abstract base classes and cannot be used directly as model field types.
List fields inherit :code:`BlankDesc` (no label configured) and :code:`Multiple` (:code:`N`) from :code:`BaseListField`.


ArrayField
------------------------------------

The basic field type to describe a container of objects, such as a list of addresses.

.. Note::

  This type can't be nested, only one level of ArrayField types is supported, you can use ModelRelationField to
  describe master-detail constructions.

.. Tip::

   In case a model needs static (non persistent) records, the :code:`getStaticChildren()` method may be implemented
   to spawn static entries. See also the custom field chapter for implementation scenarios.


AuthGroupField
------------------------------------

Returns and validates system (user) groups (found in :menuselection:`System --> Access --> Groups`)


.. csv-table:: AuthGroupField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Option [%s] not in list.", "Error message on validation failure"
   "BlankDesc", ":code:`text`", "", "Set a label for the empty option"
   "Multiple", "Y,N", "N", "Allow to select multiple options"


AuthenticationServerField
------------------------------------

Select and validate authentication providers, maintained in :menuselection:`System --> Access --> Servers`.

.. csv-table:: AuthenticationServerField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Option [%s] not in list.", "Error message on validation failure"
   "BlankDesc", ":code:`text`", "", "Set a label for the empty option"
   "Multiple", "Y,N", "N", "Allow to select multiple options"
   "Filters", ":code:`xml`", "", "A structure of regex filters per attribute to exclude certain options from the list"
   "Service", ":code:`text`", "", "Limit authentication providers to those supporting this service"

AutoNumberField
------------------------------------

An integer sequence which assigns the first unused number starting at :code:`MinimumValue` among sibling records.
The generated value overrides the configured :code:`default` when a new record is created.


.. csv-table:: AutoNumberField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "Generated sequence number", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Invalid integer value.", "Error message on validation failure"
   "MinimumValue", ":code:`int`", "1", "Minimum number also starting point of the sequence"
   "MaximumValue", ":code:`int`", ":code:`PHP_INT_MAX - 1`", "Maximum number"


Base64Field
------------------------------------
Validate if a given string contains a valid base64 decodable value.

.. csv-table:: Base64Field
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Invalid Base64-encoded string.", "Error message on validation failure"
   "Mask", ":code:`regex`", "", "Optional validation regex"
   "AllowSpaces", "Y,N", "Y", "Allow spaces or tabs"
   "AllowNewlines", "Y,N", "Y", "Allow newlines"
   "AllowSpecial", "Y,N", "Y", "Allow special control characters"


BaseSetField
------------------------------------

Base type for values separated by a configurable delimiter. Provides list handling without additional item validation.
:code:`CSVListField`, :code:`HostnameField`, :code:`IPPortField`, :code:`MacAddressField`, and :code:`NetworkField` inherit these parameters.

.. csv-table:: BaseSetField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Validation failed.", "Error message on validation failure"
   "AsList", "Y,N", "N", "Field type should return list items"
   "FieldSeparator", ":code:`text`", ":code:`,`", "Separator character to use"


BooleanField
------------------------------------

Boolean field, where 0 means :code:`false` and 1 is defined as :code:`true`

.. csv-table:: BooleanField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "0", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Value should be a boolean (0,1).", "Error message on validation failure"


CertificateField
------------------------------------

Option list with system certificates defined in :menuselection:`System --> Trust`.

.. csv-table:: CertificateField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Please select a valid certificate from the list.", "Error message on validation failure"
   "BlankDesc", ":code:`text`", "", "Set a label for the empty option"
   "Multiple", "Y,N", "N", "Allow to select multiple options"
   "Type", ":code:`ca`, :code:`crl`, :code:`cert`", ":code:`cert`", "Type of certificate to select, defaults to :code:`cert`"

CSVListField
------------------------------------

List of (comma) separated values, which can be validated using a regex.

.. csv-table:: CSVListField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "List validation error.", "Error message on validation failure"
   "Mask", ":code:`regex`", "", "Optional validation regex"
   "MaskPerItem", "Y,N", "N", "Apply regex validation to each item separately"
   "AsList", "Y,N", "Y", "Field type should return list items"
   "FieldSeparator", ":code:`text`", ":code:`,`", "Separator character to use"


ConfigdActionsField
------------------------------------

Select available configd actions, supports filters to limit the number of choices. For example, the example below
only shows actions which have a description.

.. code-block:: xml

    <command type="ConfigdActionsField">
        <filters>
            <description>/(.){1,255}/</description>
        </filters>
    </command>

.. csv-table:: ConfigdActionsField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Option [%s] not in list.", "Error message on validation failure"
   "BlankDesc", ":code:`text`", "", "Set a label for the empty option"
   "Multiple", "Y,N", "N", "Allow to select multiple options"
   "Filters", ":code:`xml`", "", "A structure of regex filters per attribute to exclude certain options from the list"



ContainerField
------------------------------------

Group child fields under a single node. Unlike :code:`ArrayField`, this describes one container rather than a list of records.
Containers have no scalar value or field-specific parameters; configure defaults on their child fields.
The model framework also creates containers for nodes without an explicit type and for individual :code:`ArrayField` records.


CountryField
------------------------------------

Select and validate countries in the world.

.. csv-table:: CountryField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Option [%s] not in list.", "Error message on validation failure"
   "BlankDesc", ":code:`text`", "", "Set a label for the empty option"
   "Multiple", "Y,N", "N", "Allow to select multiple options"
   "AddInverted", "Y,N", "N", "Add 'inverted'/excluded countries to the list, copies country codes prefixes an :code:`!` (e.g. :code:`!NL`)"


DescriptionField
------------------------------------

Validate if the input contains a valid description, meaning it should be a string of 1 to 255 characters.

.. csv-table:: DescriptionField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Description should be a string between 1 and 255 characters.", "Error message on validation failure"
   "AllowSpaces", "Y,N", "Y", "Allow spaces or tabs"
   "AllowNewlines", "Y,N", "N", "Allow newlines"
   "AllowSpecial", "Y,N", "N", "Allow special control characters"
   "Mask", ":code:`regex`", "", "Optional validation regex"


EmailField
------------------------------------

Validate if the input contains an email address.

.. csv-table:: EmailField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Email address is invalid.", "Error message on validation failure"


HostnameField
------------------------------------

Check if hostnames are valid, includes the following options:

.. csv-table:: HostnameField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "[%s] is not a valid IP address or hostname.", "Error message on validation failure"
   "IpAllowed", "Y,N", "Y", "Allow an ip address"
   "HostWildcardAllowed", "Y,N", "N", "Allow :code:`*` for all hostnames"
   "FqdnWildcardAllowed", "Y,N", "N", "Allow partial wildcard for fully qualified domain names (e.g. :code:`*.my.top.level.domain`)"
   "ZoneRootAllowed", "Y,N", "N", "Allow the zone root marker (:code:`@`)"
   "IsDNSName", "Y,N", "N", "Allow less strict names, used for various dns entries as specified by RFC2181"
   "AsList", "Y,N", "N", "Field type should return list items"
   "FieldSeparator", ":code:`text`", ":code:`,`", "Separator character to use"
   "AbsoluteNameAllowed", "Y,N", "Y", "Allow an absolute hostname ending in a dot"


IntegerField
------------------------------------

Validate if the input contains an integer value, optionally constrained by minimum and maximum values.

.. csv-table:: IntegerField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Invalid integer value.", "Error message on validation failure"
   "MinimumValue", ":code:`int`", ":code:`PHP_INT_MIN`", "Minimum number"
   "MaximumValue", ":code:`int`", ":code:`PHP_INT_MAX`", "Maximum number"


InterfaceField
------------------------------------

Option list with interfaces defined in :menuselection:`Interfaces --> Assignments`, supports filters.
The example below shows a list of non-dhcp active interfaces, for which multiple items may be selected, but at least one
should be. It defaults to :code:`lan`

.. csv-table:: InterfaceField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Option [%s] not in list.", "Error message on validation failure"
   "BlankDesc", ":code:`text`", "", "Set a label for the empty option"
   "Multiple", "Y,N", "N", "Allow to select multiple options"
   "Filters", ":code:`xml`", "", "A structure of regex filters per attribute to exclude certain options from the list"
   "AddParentDevices", "Y,N", "N", "Add parent devices in the list when not assigned"
   "AllowDynamic", "Y,N,S", "N", "Allow dynamic (hotplug) interfaces, when set to :code:`S` hotplug interfaces without a static address are ignored"

.. code-block:: xml

    <interfaces type="InterfaceField">
        <Required>Y</Required>
        <multiple>Y</multiple>
        <default>lan</default>
        <filters>
            <enable>/^(?!0).*$/</enable>
            <ipaddr>/^((?!dhcp).)*$/</ipaddr>
        </filters>
    </interfaces>


IPPortField
------------------------------------

Validates an IP:port combination (e.g. :code:`192.168.1.1:22`). Can be used to validate a single item or a list of items and can optionally
enforce either ipv4 or ipv6 addresses.

.. csv-table:: IPPortField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Invalid IP-port combination.", "Error message on validation failure"
   "AsList", "Y,N", "N", "Field type should return list items"
   "FieldSeparator", ":code:`text`", ":code:`,`", "Separator character to use"
   "AddressFamily", ":code:`ipv4`, :code:`ipv6`", "", "Which address family to use, blank means ipv4+ipv6"
   "PortOptional", "Y,N", "N", "Allow an address without a port"
   "HostnameAllowed", "Y,N", "N", "Allow a hostname instead of an IP address"


JsonAuditField
------------------------------------

Specialized :code:`JsonField` for creation and update metadata and a user note.
The :code:`update($username, $description)` method records the username, time, and description in :code:`created` and :code:`updated`.
Structured input accepts only :code:`userdata.note`; audit metadata is maintained through :code:`update()`.
It inherits the parameters and serialization limit of :code:`JsonField`.

.. Hint::

   :code:`JsonAuditField` is special: it implements the :code:`IStructuredInput` marker interface.
   This tells the model API to accept structured array input for the field, while its value is stored as a scalar
   Base64-encoded JSON string rather than as child model nodes.

The decoded structure has the following schema, with empty strings for values that have not been set:

.. code-block:: json

    {
        "created": {
            "username": "",
            "time": "",
            "description": ""
        },
        "updated": {
            "username": "",
            "time": "",
            "description": ""
        },
        "userdata": {
            "note": ""
        }
    }

:code:`created` records the first call to :code:`update()`, while :code:`updated` records the most recent call.
Both contain the supplied username and description, plus a Unix timestamp stored as a string with two decimal places.
:code:`getNodeData()` also adds a :code:`%time` display value in :code:`YYYY-MM-DD HH:MM:SS` format to each populated audit entry.
This display value is not part of the stored schema.

To change the user note, supply the following structured value for the field (nested under its name in the model API request):

.. code-block:: json

    {
        "userdata": {
            "note": "Reason for this configuration change."
        }
    }

Supplying :code:`created` or :code:`updated` through this input does not change the audit metadata.

.. csv-table:: JsonAuditField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Invalid JSON type.", "Error message on validation failure"


JsonField
------------------------------------

Store JSON as a Base64-encoded string and validate the decoded JSON.
The :code:`serialize(array $value)` and :code:`deserialize()` methods convert between PHP arrays and the stored representation.
:code:`serialize()` rejects JSON larger than 1 MiB; this limit is not an XML parameter.

.. csv-table:: JsonField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Invalid JSON type.", "Error message on validation failure"


JsonKeyValueStoreField
------------------------------------

A construct to validate against a json dataset retrieved via configd, such as

.. code-block:: xml

    <program type="JsonKeyValueStoreField">
      <ConfigdPopulateAct>syslog list applications</ConfigdPopulateAct>
      <SourceFile>/tmp/syslog_applications.json</SourceFile>
      <ConfigdPopulateTTL>20</ConfigdPopulateTTL>
      <SortByValue>Y</SortByValue>
    </program>


In which case :code:`syslog list applications` is called to retrieved options, which is valid for 20 seconds (TTL) before fetching again.

.. csv-table:: JsonKeyValueStoreField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Option [%s] not in list.", "Error message on validation failure"
   "BlankDesc", ":code:`text`", "", "Set a label for the empty option"
   "Multiple", "Y,N", "N", "Allow to select multiple options"
   "ConfigdPopulateAct", ":code:`text`", "", "Configd command responsible for the data"
   "SourceFile", ":code:`text`", "", "Temporary filename where results are stored"
   "ConfigdPopulateTTL", ":code:`int`", "3600", "Time To Live in seconds"
   "SortByValue", "Y,N", "N", "Sort by value, default sorts by key"
   "SourceField", ":code:`text`", "", "Sibling field whose basename is substituted into the SourceFile pattern"
   "SelectAll", "Y,N", "N", "Select all available options when the field is empty"


LegacyLinkField
------------------------------------

Read-only pointer to legacy config data, reads (single) property from the legacy configuration and returns its content
when it exists (:code:`null` if xml item doesn't exist).

The following example would read the enable property from the config xml, which resides in :code:`<ipsec><enable>1</enable></ipsec>`

.. code-block:: xml

    <enabled type="LegacyLinkField">
        <Source>ipsec.enable</Source>
    </enabled>


.. Note::

      Values stored into this fieldtype will be discarded without further notice, which practically means the target structure
      will always contain an empty field as long as its used as a pointer.
      When functionality migrates to mvc, you can switch the type and supply migration code to load the initial values.


.. csv-table:: LegacyLinkField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "Source", ":code:`text`", "", "Dot-separated path to the legacy configuration property"


MacAddressField
------------------------------------

Validate if the given value (or multiple values) is a valid MAC address.

.. csv-table:: MacAddressField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Invalid MAC address.", "Error message on validation failure"
   "AsList", "Y,N", "N", "Field type should return list items"
   "FieldSeparator", ":code:`text`", ":code:`,`", "Separator character to use"


ModelRelationField
------------------------------------

Define relations to other nodes in the model, such as to point the attribute :code:`pipe` to a :code:`pipe` node in the TrafficShaper model.

.. code-block:: xml

    <pipe type="ModelRelationField">
        <Model>
            <pipes>
                <source>OPNsense.TrafficShaper.TrafficShaper</source>
                <items>pipes.pipe</items>
                <display>description</display>
            </pipes>
        </Model>
    </pipe>

To display multiple fields, the :code:`display_format` is required.

.. code-block:: xml

    <pipe type="ModelRelationField">
        <Model>
            <pipes>
                <source>OPNsense.TrafficShaper.TrafficShaper</source>
                <items>pipes.pipe</items>
                <display>number,description</display>
                <display_format>%s - %s</display_format>
            </pipes>
        </Model>
    </pipe>

.. csv-table:: ModelRelationField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Option [%s] not in list.", "Error message on validation failure"
   "BlankDesc", ":code:`text`", "", "Set a label for the empty option"
   "Multiple", "Y,N", "N", "Allow to select multiple options"
   "Model", ":code:`xml`", "", "structure as described in the sample above"
   "Sorted", "Y,N", "N", "Preserve the order of selected items instead of sorting by label"
   "DisableCache", "Y,N", "N", "Reload related model data instead of reusing cached model content"

Each named source inside :code:`Model` accepts the following settings:

.. csv-table:: ModelRelationField source settings
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "source", ":code:`text`", "", "Model class name in dot notation; required"
   "items", ":code:`text`", "", "Path to the records in the source model; required"
   "display", ":code:`text`", "", "Comma separated list of fields to display; required"
   "display_format", ":code:`text`", ":code:`%s`", ":code:`vsprintf()` format string"
   "filters", ":code:`xml`", "", "Regex filters per attribute to restrict the source records"


NetworkAliasField
------------------------------------

Validate if the value is a valid network address (IPv4, IPv6), special net or alias.
Predefined special networks contain the following choices:

  * any
      *   any network
  * (self)
      *   This firewall
  * [interface]
      *   Interface network, where interface is one of :code:`lan`, :code:`wan`, :code:`opt[XX]` (e.g. opt1, opt2)
  * [interface]ip
      *   Interface address

All network/host type aliases (including, but not limited to GeoIP) defined in :menuselection:`Firewall -> Aliases` are
also valid choices.



.. csv-table:: NetworkAliasField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "%s is not a valid source IP address or alias.", "Error message on validation failure; the default includes the current field value"
   "BlankDesc", ":code:`text`", "", "Set a label for the empty option"
   "Multiple", "Y,N", "N", "Allow to select multiple options"


NetworkField
------------------------------------

Validate if the value is a valid network address (IPv4, IPv6).

.. csv-table:: NetworkField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Please specify a valid network segment or IP address.", "Error message on validation failure"
   "NetMaskRequired", "Y,N", "N", "Is a netmask required"
   "NetMaskAllowed", "Y,N", "Y", "Is a netmask allowed"
   "AddressFamily", ":code:`ipv4`, :code:`ipv6`", "", "Which address family to use, blank means ipv4+ipv6"
   "FieldSeparator", ":code:`text`", ":code:`,`", "Separator character to use"
   "WildcardEnabled", "Y,N", "Y", "Allow the use of the :code:`any` clause"
   "AsList", "Y,N", "N", "Field type should return list items"
   "Strict", "Y,N", "N", "Disallow the usage of host bits when a netmask is used"

NumericField
------------------------------------

Validate input to be of numeric type.


.. csv-table:: NumericField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Invalid numeric value.", "Error message on validation failure"
   "MinimumValue", ":code:`number`", "-99999999999999.0", "Minimum number"
   "MaximumValue", ":code:`number`", "99999999999999.0", "Maximum number"


OptionField
------------------------------------

Validate against a static list of options.

.. csv-table:: OptionField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Option [%s] not in list.", "Error message on validation failure"
   "BlankDesc", ":code:`text`", "", "Set a label for the empty option"
   "Multiple", "Y,N", "N", "Allow to select multiple options"
   "OptionValues", ":code:`xml`", "", "Xml structure containing keys and values, when keys should be numeric, the value tag is also supported :code:`<opt1 value='1'>option1</opt1>`"


When the list of available options is relatively large, its also possible to nest the options one level, which
generates :code:`<optgroup>`  clauses in our model. As of 24.1 they can be defined using the following structure:

.. code-block:: xml

    <field type="OptionField">
        <OptionValues>
            <opt1 value='option group 1'>
               <opt1 value='option1'>option 1</opt1>
            </opt1>
            <option_group2>
               <opt2>option 2</opt2>
            </option_group2>
        </OptionValues>
    </field>



PortField
------------------------------------

Check if the input contains a valid port number or (optionally) predefined service name. Can be a range when
:code:`EnableRanges` is set to :code:`Y`.


.. csv-table:: PortField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Please specify a valid port number (1-65535).", "Error message on validation failure"
   "BlankDesc", ":code:`text`", "", "Set a label for the empty option"
   "Multiple", "Y,N", "N", "Allow to select multiple options, when set the type is treated as a list"
   "EnableWellKnown", "Y,N", "N", "Allow the usage of well known names such as 'http' and 'ssh'"
   "EnableRanges", "Y,N", "N", "Allow the usage of ranges, such as :code:`80-100`"
   "EnableAlias", "Y,N", "N", "Allow firewall aliases of type port"


ProtocolField
------------------------------------

List field type to validate if the provided value is a valid protocol name as defined by /etc/protocols
(e.g. TCP, UDP). The :code:`any` option is added when :code:`Required` is :code:`Y`.

.. csv-table:: ProtocolField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Option [%s] not in list.", "Error message on validation failure"
   "BlankDesc", ":code:`text`", "", "Set a label for the empty option"
   "Multiple", "Y,N", "N", "Allow to select multiple options"
   "AddOptions", ":code:`xml`", "", "Add or override protocol options"
   "ChangeCase", ":code:`UPPER`, :code:`LOWER`", ":code:`UPPER`", "Convert protocol names to this case; any remains lowercase"


StrictTextField
------------------------------------

Validate regular text using a regex.

This field disables some special characters in text by default.

.. csv-table:: StrictTextField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Text does not validate.", "Error message on validation failure"
   "AllowSpaces", "Y,N", "N", "Allow spaces or tabs"
   "AllowNewlines", "Y,N", "N", "Allow newlines"
   "AllowSpecial", "Y,N", "N", "Allow special control characters"
   "Mask", ":code:`regex`", "", "Optional validation regex"


TextField
------------------------------------

Validate regular text using a regex.

.. csv-table:: TextField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Text does not validate.", "Error message on validation failure"
   "AllowSpaces", "Y,N", "Y", "Allow spaces or tabs"
   "AllowNewlines", "Y,N", "Y", "Allow newlines"
   "AllowSpecial", "Y,N", "Y", "Allow special control characters"
   "Mask", ":code:`regex`", "", "Optional validation regex"


UniqueIdField
------------------------------------

Generate unique identifiers using PHP :code:`uniqid()`.
A new identifier is generated for an empty field when a record is created.

.. csv-table:: UniqueIdField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "Generated unique ID when empty", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Validation failed.", "Error message on validation failure"


UpdateOnlyTextField
------------------------------------

Write only text fields, can be used to store passwords

.. csv-table:: UpdateOnlyTextField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Text does not validate.", "Error message on validation failure"
   "Mask", ":code:`regex`", "", "Optional validation regex"
   "AllowSpaces", "Y,N", "Y", "Allow spaces or tabs"
   "AllowNewlines", "Y,N", "Y", "Allow newlines"
   "AllowSpecial", "Y,N", "Y", "Allow special control characters"


UrlField
------------------------------------

Validate if the input contains a valid URL.

.. csv-table:: UrlField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Invalid URL.", "Error message on validation failure"


VirtualIPField
------------------------------------

Select a virtual address defined in :menuselection:`Interfaces -> Virtual IPs -> Settings`, use with a bit of care as
the keys (addresses) are subjected to change.

.. csv-table:: VirtualIPField
   :header: "Parameter", "Options", "Default", "Purpose"
   :widths: 30, 20, 20, 40

   "default", ":code:`text`", "", "Default value for new attributes"
   "Required", "Y,N", "N", "Mark field as required"
   "ValidationMessage", ":code:`text`", "Option [%s] not in list.", "Error message on validation failure"
   "BlankDesc", ":code:`text`", "", "Set a label for the empty option"
   "Multiple", "Y,N", "N", "Allow to select multiple options"
   "Type", ":code:`text`", ":code:`*`", "The virtual ip type to select, :code:`*` for all (default)"
   "Key", ":code:`legacy`, :code:`mvc`", ":code:`legacy`", "Use the subnet address as key by default, or the UUID when set to mvc"

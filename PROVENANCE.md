# Provenance

Imported from the PyPI source distribution of bflb-mcu-tool 1.10.0 by Bouffalo Lab (MIT, see LICENSE):

- URL: https://files.pythonhosted.org/packages/df/51/1e4ffd4f8d2871a651ad8b2b05602d41547d793b568e0da88bce0c0ff029/bflb-mcu-tool-1.10.0.tar.gz
- sha256: cd09a9b2a5652ad8623ae275a49179c48edd8c90a893851000b08e3b104a46ac

Upstream has no public source repository; the sdist is the source. The first commit of this
repository is the sdist unpacked, unchanged, except for the files listed below.

## Not imported

The sdist also bundles prebuilt third-party programs, libraries and probe firmware (SEGGER J-Link,
T-Head CK-Link, Windows builds of OpenOCD, libusb, libftdi, genromfs and Cygwin). They are not
Bouffalo Lab's code, the MIT grant does not cover them, and some of their licences do not allow
redistribution here. They are only used by the J-Link, CK-Link and OpenOCD interfaces and by
romfs image building; the UART interface does not use them. They are left out of this
repository. To use those interfaces, copy them from the sdist above:

```
7d47dfd536547dbfc35a42117aefe44e721d7348d3526d454ea57f0d3fbc7756  bflb_mcu_tool/utils/cklink/libScripts.so
a7ce5e3ab89895f02ad5d55f6b2090c3882ba5f4e12fbd9b96f0ed1712e2a1f6  bflb_mcu_tool/utils/cklink/libstdc++.so.6
2484059479b1cd680bbe3b9547c14c4896db26aebc7dac8a29bd4bdf2f93f495  bflb_mcu_tool/utils/cklink/libTarget.so
1269e6338da5ee738b4b4a24c091773a56559f0b515d002624e675e854c3ea3a  bflb_mcu_tool/utils/cklink/libusb-1.0.dll
2b8c0445011762821bff4c0185adf1baac7c62e8665a61d37bfe06cb1e540443  bflb_mcu_tool/utils/cklink/libusb-1.0.so
dfb7b7c877153471a2a0bb5dd88812a83da0b79e5a4612ec77ebfce439fd8ed2  bflb_mcu_tool/utils/cklink/libUtils.so
d3ce75812128fa49fd160da5e19ae38c1210ecfb5e4dcc333fd5984f7659ffb3  bflb_mcu_tool/utils/cklink/libXml.so
592853388dc590605a2fe670f690dc2164406bd1a73c6eb2b456f067c8819bdf  bflb_mcu_tool/utils/cklink/links/CK-Link/cklink_lite_iap.hex
8196bbf195e837a8d116e1f263f9fd9200934019a33c0df179d53069bdf2cb30  bflb_mcu_tool/utils/cklink/links/CK-Link/cklink_lite_v1.hex
40605694141ee5db419788cb2e9f48df474d5a8861204d890abeca8fedbd0d9e  bflb_mcu_tool/utils/cklink/links/CK-Link/cklink_lite_v1.iic
00d3fc732f86790a7afc2cc9f86c3fbf2a70475f7d74112f39c220c44e71f13b  bflb_mcu_tool/utils/cklink/links/CK-Link/cklink_lite.hex
9a6f0ec269120c48bc5abd1fc48429c8bf0915ef66e66493641afdc476ff58ac  bflb_mcu_tool/utils/cklink/links/CK-Link/cklink_pro.bit
ba13eb20d989b2198a1f73fa9d2f3712d9955b206fe4f98bc2dd37314a3831b2  bflb_mcu_tool/utils/cklink/links/CK-Link/cklink_pro.hex
f6a0df8eb9fe577b158f572d5ebd10dd390c143880d75dbd2619cac1f0e1e71f  bflb_mcu_tool/utils/cklink/links/CK-Link/cklink_pro.iic
aba4cd115057300a69be52463e0efc436536c9eefc70d6caf660ccd2ef480186  bflb_mcu_tool/utils/cklink/links/CK-Link/cklink_v1.bit
ed78c0e33f2666c4c71c6b581da00a0b55e1ac027b5e7acf37ea50feca1fc44c  bflb_mcu_tool/utils/cklink/links/CK-Link/cklink_v1.hex
e17f49b6da2d5973cca255f7aabebb483eb044ced0269f061018ac386e599aad  bflb_mcu_tool/utils/cklink/links/CK-Link/cklink_v1.iic
5fc6021dd417d790ec2fe540f7c45968129a21c844a64fb12ce15861eabf4285  bflb_mcu_tool/utils/cklink/links/CK-Link/Cklink.dll
1cfc86e4beaf526628757e673b365bcc3c3713ac6dc54eff59277c7a287c52aa  bflb_mcu_tool/utils/cklink/links/CK-Link/Legency_ckjaguar.iic
46d40c68dfc2054b873f06e032b653bce80f0424e22665ffa9c3bb38fe3b77cf  bflb_mcu_tool/utils/cklink/links/CK-Link/libCklink.so
f0c8a17da560cf6b7a79670a014a1def72a6ff1a3066c35a290550e26561cfd4  bflb_mcu_tool/utils/cklink/Target.dll
35753d7e94d8a444aa07604a286bd379763ab5bcd64cf267061e0e541a64e9d6  bflb_mcu_tool/utils/cklink/Utils.dll
be98b94fac083b8dfa5ec0a07224c8515fb16d01099a78771b5732399eee3a14  bflb_mcu_tool/utils/cklink/XmlParser.dll
40ef6e70855f46239257aaf23e04273ef8bb10b0e22df0ed290d4419fbeacbbf  bflb_mcu_tool/utils/genromfs/cygwin1.dll
59651a582ce9dfcc3225e56f0c2f1075d31653116bad19817d1be9973b58cb83  bflb_mcu_tool/utils/genromfs/genromfs_amd64
91e3f7947ae5bd559b03f4a046a9cf277e9004ddef288bfa44329a33fac54d29  bflb_mcu_tool/utils/genromfs/genromfs_arm64
697760e8ed3f5ee23d4f3f9d15287e761419a05bbbf6721939f9d720412219f8  bflb_mcu_tool/utils/genromfs/genromfs_armel
4fe045ae1c5510ea6cf889ffeada78fba8172d586135ddafa40f20163083c29a  bflb_mcu_tool/utils/genromfs/genromfs.exe
d15d5a24dc86f135c0b1fafeb89f0e577691b6a85f3a19c773b3e20d0b95bbe5  bflb_mcu_tool/utils/jlink/JLink_x64.dll
0340130e7ad4f90ea8f8973c42a34a6508f0c5f6e988d532bb03de9060fdfc04  bflb_mcu_tool/utils/jlink/JLink.exe
092abd9cc78d552cf2dfa5b4192e4e3bb77a8082379c7deb6a9fbec766d565f0  bflb_mcu_tool/utils/jlink/JLinkARM.dll
f3b191511ed5552e22fc9570f74c425a1db54f2d12df4d1d35f99acc68e7e7f9  bflb_mcu_tool/utils/jlink/libjlinkarm.dylib
62cb59dafa7cf7ff6f6ba5d8ae5c175cf0e90d94f99a81cab348b1cb6c12cd89  bflb_mcu_tool/utils/openocd/libftdi1.dll
0c3c67f738f3fcdbd947e9b21b76d8ff36bf514ecfdc6238fcdb763d05ef9226  bflb_mcu_tool/utils/openocd/libusb-0-1-4.dll
6b1b55ede29bc04b8c4aae1a4345c83b5e45a5aa891deb51f8f338278242c75d  bflb_mcu_tool/utils/openocd/libusb-1.0.dll
fa16629b7c112c2a22fad27c2d5e5867866fd49e534f4a5161f97467c09698c3  bflb_mcu_tool/utils/openocd/libusb0.dll
f8fc69198ff80aa30703752a316c08abb8b3074387323b01b36eea763c4d4dab  bflb_mcu_tool/utils/openocd/openocd.exe
```

# Jolla PTT Bridge 0.4.0 – testattu versio

Testattu alkuperäinen versio: Jolla Phone 2026, Sailfish OS 5.2, Inrico B02PTT-A522 ja Zello. Lukittu näyttö, uudelleenyhdistäminen ja automaattikäynnistys toimivat. Myös asetustiedostoa käyttävä RPM-versio on testattu onnistuneesti samalla laitteella, mukaan lukien lukittu näyttö, uudelleenyhdistäminen ja uudelleenkäynnistys. Muita laitteita sekä poistoa ja palautusta ei ole testattu.

## RPM-paketin rakentaminen

Asenna rakennustyökalut testatulla Jollalla root-käyttäjänä:

```sh
devel-su
pkcon install rpm-build
exit
```

Lataa ja pura GitHubin lähdekoodi. Siirry purettuun hakemistoon ja rakenna tavallisena käyttäjänä:

```sh
sh build.sh
```

Valmis paketti: `rpmbuild/RPMS/noarch/jolla-ptt-bridge-0.4.0-2.noarch.rpm`.

Spec ohittaa staattisten arkistojen strip-käsittelyn, koska BusyBox xargs ei tue `-d`-valitsinta eikä paketissa ole käännettyjä binäärejä. Tarkista riippuvuudet muilla laitteilla. RPM sisältää MIT-lisenssin ja molempien kielten ohjeet. RPM on allekirjoittamaton. Release 2 on läpäissyt RPM:n asennustestin asentamatta pakettia; uudelleen rakennetun paketin toimintatesti on vielä tekemättä.

Projekti on lisensoitu [MIT-lisenssillä](LICENSE).

## Asennus
Älä korvaa toimivaa asennusta ilman varmuuskopiota. Pysäytä vanha palvelu komennolla `systemctl disable --now jolla-ptt.service`. Asenna rakennettu RPM rootina komennolla `pkcon install-local /polku/pakettiin.rpm`. Pariliitä tangentti Sailfishissa. Tarkista laitepolku komennolla `busctl tree org.bluez`. Muokkaa /etc/jolla-ptt.conf ja aseta PTT_DEVICE vastaamaan oikeaa hci-sovitinta ja laitepolkua. Käynnistä Zello, sitten `systemctl start jolla-ptt.service`. Tarkista `journalctl -u jolla-ptt.service -f`. Testaa PTT, lukittu näyttö ja virrankatkaisu. Ota automaattikäynnistys käyttöön vasta onnistuneen testin jälkeen: `systemctl enable jolla-ptt.service`.

## Tekniikka ja rajoitukset
BlueZ ProfileManager1 rekisteröi autentikoidun SPP-asiakkaan (UUID 1101, kanava 1). +PTT=P ja +PTT=R muunnetaan eksplisiittisiksi com.zello.ptt.down/up -broadcast-viesteiksi vastaanottajalle com.loudtalks/com.zello.ui.PttButtonReceiver appsupport-attach-komennolla. Yhteyskatkon jälkeen uusi profiili rekisteröidään kolmen sekunnin viiveellä. Palvelu toimii rootina eikä käynnistä AppSupportia pakolla. Sillalla ei ole omaa verkkopalvelua. Zello voi tarvita verkkoa. Lähetyksen vapautus yhteyskatkossa on best effort; mikrofonireititystä ei ole varmistettu. Android- tai BlueZ-päivitykset voivat rikkoa toiminnan.

## Varmuuskopiointi ja poisto
Säilytä RPM, lähdekoodi, /etc/jolla-ptt.conf ja alkuperäinen tar.gz yksityisessä varmuuskopiossa. Tavallinen Sailfish-varmuuskopio ei takaa näiden palautusta. Poisto: `systemctl disable --now jolla-ptt.service`, sitten `pkcon remove jolla-ptt-bridge`. Vanhan asennuksen palautus: pura oma alkuperäinen tar.gz rootina juurihakemistoon, suorita `systemctl daemon-reload` ja `systemctl enable --now jolla-ptt.service`. Varmista ennen purkamista arkiston sisältö. Älä julkaise omaa MAC-osoitetta sisältävää alkuperäistä varmuuskopiota.

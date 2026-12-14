# Multi-Protocol Gateway MQTT + Zigbee Bridge

## Архітектура

```mermaid
flowchart TB
    subgraph Clients["Clients / Automation"]
        UI[OpenHAB UI / Sitemap]
        REST[REST API]
        External[External Systems]
    end

    subgraph OpenHAB["OpenHAB Hub"]
        Rules[Rules Engine<br/>Protocol Bridge]
        Items[Unified Items Model]
        MQTTBind[MQTT Binding]
        Persist[Persistence<br/>MapDB + RRD4J]
    end

    subgraph Protocols["Protocol Layer"]
        MQTTBroker[Mosquitto MQTT Broker]
        ZigbeeSim[Zigbee Emulator<br/>MQTT-based]
    end

    subgraph Devices["Virtual Devices"]
        MQTTSensors[MQTT Sensors<br/>Temp / Humidity / Motion]
        ZigbeeDevices[Zigbee Devices<br/>Light / Switch / Temp]
    end

    UI --> Items
    REST --> Items
    External --> REST
    Items --> Rules
    Rules --> MQTTBind
    MQTTBind --> MQTTBroker
    MQTTBroker --> MQTTSensors
    MQTTBroker --> ZigbeeSim
    ZigbeeSim --> ZigbeeDevices
    Rules --> Persist
    Items --> Persist
```

## Протокольна трансформація

### MQTT → OpenHAB
1. Симулятор публікує JSON на топіки (`mqtt/sensors/temp`, тощо)
2. MQTT Binding читає через `JSONPATH:$.value`
3. Значення потрапляє в Items (`MQTT_Temperature`)
4. Rules синхронізують у Unified Model

### Zigbee → OpenHAB (емуляція)
Zigbee емулюється через MQTT (аналог Zigbee2MQTT):
- Coordinator емулюється симулятором
- Пристрої публікують на `zigbee/*` топіки
- Pairing workflow: Item `Zigbee_PairMode`
- Mesh: симуляція через `linkquality`

### Unified Data Model
Всі пристрої з обох протоколів зводяться до єдиних Items:
- `Unified_Temperature` (AVG з обох джерел)
- `Unified_Light`, `Unified_Motion`, `Unified_Switch`

### Cross-protocol Automation
- MQTT Motion → автоматично вмикає Zigbee Light
- Zigbee Switch → керує MQTT Motion
- Двостороння синхронізація стану

### Error Handling
- MQTT Binding має автоматичний reconnect
- Rules відстежують статус coordinator
- Availability topics для кожного пристрою

## REST API

OpenHAB надає єдиний REST API для всіх пристроїв.

### Базовий URL
```
http://localhost:8080/rest
```

### Основні ендпоінти

| Метод | Endpoint | Опис |
|-------|----------|------|
| GET | `/rest/items` | Список усіх Items |
| GET | `/rest/items/Unified_Temperature` | Стан конкретного Item |
| POST | `/rest/items/Unified_Light` | Надіслати команду (`ON`/`OFF`) |
| GET | `/rest/things` | Список Things (пристроїв) |
| GET | `/rest/sitemaps/unified` | Sitemap |
| GET | `/rest/persistence/items/Unified_Temperature` | Історичні дані |


### Unified endpoints (через Items)
Всі пристрої доступні через єдиний набір Items з префіксом `Unified_*`.

## Структура конфігурації

```
openhab/conf/
├── items/
│   ├── mqtt.items          # MQTT пристрої
│   └── unified.items       # Єдина модель
├── things/
│   ├── mqtt.things         # MQTT Binding
│   └── zigbee.things       # Zigbee емуляція
├── rules/
│   └── bridge.rules        # Синхронізація + автоматизації
├── sitemaps/
│   └── unified.sitemap     # Dashboard
├── persistence/
│   └── mapdb.persist       # Історія
└── services/
    └── addons.cfg          # Bindings
```

## Пристрої

### MQTT Sensors (3+)
| Пристрій | Topic | Тип |
|----------|-------|-----|
| Temperature | `mqtt/sensors/temp` | Number |
| Humidity | `mqtt/sensors/humidity` | Number |
| Motion | `mqtt/sensors/motion` | Switch |

### Zigbee Devices (3+)
| Пристрій | Topic | Тип |
|----------|-------|-----|
| Light | `zigbee/light/*` | Switch + Brightness |
| Switch | `zigbee/switch/*` | Switch |
| Temperature | `zigbee/temp/*` | Number + LinkQuality |

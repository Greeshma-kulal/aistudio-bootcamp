import json

faqs = [
    ("What causes motor overheating?", "Overloading, poor ventilation or bearing friction."),
    ("Why is the motor vibrating?", "Possible causes include imbalance, misalignment and worn bearings."),
    ("What causes bearing failure?", "Poor lubrication, contamination or excessive load."),
    ("How can bearing temperature be monitored?", "Use a suitable temperature sensor and monitoring system."),
    ("Why does a pump lose pressure?", "Possible causes include blockage, leakage or impeller damage."),
    ("What causes pump cavitation?", "Insufficient pressure at the pump inlet."),
    ("Why is the pump making noise?", "Possible causes include cavitation or mechanical wear."),
    ("What is preventive maintenance?", "Scheduled maintenance to reduce equipment failures."),
    ("What is predictive maintenance?", "Using equipment condition data to predict possible failures."),
    ("What is corrective maintenance?", "Repairing equipment after a fault has been detected."),
    ("Why does a conveyor belt slip?", "Incorrect belt tension, wear or contamination."),
    ("What causes conveyor misalignment?", "Uneven loading or incorrect roller alignment."),
    ("Why does a gearbox overheat?", "Possible causes include inadequate lubrication or excessive load."),
    ("What causes gearbox noise?", "Worn gears, damaged bearings or misalignment."),
    ("What is equipment downtime?", "The period during which equipment is unavailable."),
    ("What is an emergency stop?", "A safety control used to stop equipment in an emergency."),
    ("What causes electrical short circuits?", "Damaged insulation or unintended electrical contact."),
    ("Why does a circuit breaker trip?", "Overcurrent, short circuits or other electrical faults."),
    ("What is a pressure sensor?", "A device that measures fluid or gas pressure."),
    ("What is a temperature sensor?", "A device that measures temperature."),
    ("What is a vibration sensor?", "A device that measures mechanical vibration."),
    ("What is a proximity sensor?", "A sensor that detects nearby objects without physical contact."),
    ("What is sensor calibration?", "Checking sensor readings against a known reference."),
    ("What is PLC?", "A programmable logic controller used for industrial automation."),
    ("What is SCADA?", "A system for supervisory control and data acquisition."),
    ("What is industrial IoT?", "Connected industrial devices that exchange operational data."),
    ("What causes hydraulic leakage?", "Damaged seals, loose connections or worn components."),
    ("Why does hydraulic oil overheat?", "Possible causes include excessive load or cooling problems."),
    ("What is lubrication?", "Applying lubricant to reduce friction between moving surfaces."),
    ("What causes excessive friction?", "Insufficient lubrication or damaged contacting surfaces."),
    ("What is corrosion?", "Material deterioration caused by chemical or environmental reactions."),
    ("What is equipment inspection?", "Examining equipment to identify defects or abnormal conditions."),
    ("What is a maintenance schedule?", "A planned timetable for maintenance activities."),
    ("What is a work order?", "A document describing an assigned maintenance task."),
    ("What is root cause analysis?", "A method for identifying the underlying cause of a problem."),
    ("What is fault detection?", "Identifying abnormal equipment conditions."),
    ("What is anomaly detection?", "Identifying patterns that differ from normal behavior."),
    ("What is equipment monitoring?", "Tracking equipment condition and performance."),
    ("What is a maintenance log?", "A record of equipment maintenance activities."),
    ("What is MTBF?", "Mean time between failures."),
    ("What is MTTR?", "Mean time to repair."),
    ("What is equipment availability?", "The proportion of time equipment is ready for operation."),
    ("What is asset management?", "Managing equipment throughout its operational lifecycle."),
    ("What is thermal imaging?", "Using infrared imaging to identify temperature patterns."),
    ("What is an acoustic sensor?", "A device used to detect sound signals."),
    ("What is load monitoring?", "Tracking the load applied to equipment."),
    ("What is energy monitoring?", "Measuring and tracking energy consumption."),
    ("What is a maintenance alert?", "A notification indicating that equipment needs attention."),
    ("What is a digital twin?", "A virtual representation of a physical asset or system."),
    ("What is condition-based maintenance?", "Maintenance based on the actual condition of equipment.")
]

data = [
    {"id": i, "question": q, "answer": a}
    for i, (q, a) in enumerate(faqs, start=1)
]

tests = [
    {"query": "Why is my electric motor getting too hot?", "expected_id": 1},
    {"query": "My pump cannot maintain water pressure", "expected_id": 5},
    {"query": "How can we forecast machine breakdowns?", "expected_id": 9},
    {"query": "The conveyor belt keeps slipping", "expected_id": 11},
    {"query": "Why is the electrical breaker switching off?", "expected_id": 18},
    {"query": "Which device measures mechanical vibrations?", "expected_id": 21},
    {"query": "How do I verify the accuracy of a sensor?", "expected_id": 23},
    {"query": "How to find the underlying reason for a failure?", "expected_id": 35},
    {"query": "What is the average time needed to repair equipment?", "expected_id": 41},
    {"query": "Virtual model of a physical machine", "expected_id": 49}
]

with open("faqs.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4)

with open("test_queries.json", "w", encoding="utf-8") as f:
    json.dump(tests, f, indent=4)

print(f"Created {len(data)} FAQ entries")
print(f"Created {len(tests)} test queries")
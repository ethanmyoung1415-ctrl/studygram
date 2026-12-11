// Added questions check the remaining narrated teaching points, in reel order.
const bloodMiniAdditions = {
  101: [
    ["What are the top and bottom layers of a centrifuged sample?", "Plasma on top and packed red cells at the bottom", "Packed red cells on top and plasma at the bottom", "Buffy coat on top and plasma at the bottom", "Platelets on top and white cells at the bottom"]
  ],
  102: [
    ["Where does oxygen first bind to hemoglobin in the route shown?", "The lungs", "Tissue capillaries", "Bone marrow", "The spleen"],
    ["How many oxygen molecules can one hemoglobin molecule carry?", "Up to four", "Only one", "Exactly eight", "None"],
    ["What does the thin-centered disc shape give a red cell?", "A large surface area relative to its volume", "A large nucleus", "The ability to make antibodies", "A fibrin mesh"]
  ],
  103: [
    ["Why does making more red cells help when oxygen delivery is low?", "It increases the blood’s oxygen-carrying capacity", "It removes hemoglobin", "It reduces the amount of oxygen in the blood", "It converts plasma into platelets"]
  ],
  104: [
    ["Which name refers to severe beta thalassemia in Ian’s case?", "Cooley’s anemia", "Mononucleosis", "Hemophilia A", "Polycythemia"],
    ["What did reduced beta-globin production affect in Ian’s red cells?", "Hemoglobin", "Fibrinogen", "Antibody production", "Rh status"]
  ],
  105: [
    ["Under which condition can sickle hemoglobin form the fibers shown?", "Low oxygen", "High platelet count", "Excess plasma protein", "High blood calcium"],
    ["Besides blocking small vessels, what can happen to sickled cells?", "They can break down early", "They become white cells", "They turn into fibrin", "They begin to carry more oxygen"],
    ["What proportion is expected to have sickle cell disease when both parents are carriers?", "One in four", "None", "One in two", "All"]
  ],
  106: [
    ["Which white blood cells help defend against parasites and can contribute to allergies?", "Eosinophils", "Monocytes", "Neutrophils", "Lymphocytes"],
    ["What can basophils release?", "Histamine and heparin", "EPO and hemoglobin", "Fibrin and thrombin", "Anti-A and anti-B only"],
    ["Which cells can present antigen in the reel’s examples?", "Dendritic cells", "Red blood cells", "Platelets", "Fibrin strands"],
    ["What is one role of T cells?", "Help coordinate immunity or kill affected cells", "Carry oxygen", "Become red blood cells", "Make the platelet plug"]
  ],
  107: [
    ["What does CBC stand for?", "Complete blood count", "Circulating blood clot", "Cell binding coefficient", "Capillary blood circulation"],
    ["What can the abnormal immature cells do in acute lymphoblastic leukemia?", "Crowd out healthy blood-cell production in marrow", "Increase red cell oxygen binding", "Turn platelets into plasma", "Change blood from A to B"]
  ],
  108: [
    ["How is the virus that commonly causes mono usually spread?", "Through saliva", "By the Rh factor", "By platelet clumping", "Through an ABO mismatch"],
    ["Which symptom combination was described for mono?", "Fever, sore throat, and swollen lymph nodes", "Broken bone, rash, and low blood sugar", "Hearing loss and a missing pulse", "Easy bruising with no other symptoms"],
    ["Which everyday activity does the reel rule out as a way to transmit HIV?", "Shaking hands", "Sharing injection equipment", "Contact with infected blood through shared injection equipment", "Sharing a used needle"]
  ],
  109: [
    ["What does vascular spasm do near a break?", "Temporarily reduces blood flow", "Increases blood flow", "Adds antigens to red cells", "Stops red cell production"],
    ["Which conversion makes the mesh that reinforces the platelet plug?", "Thrombin converts fibrinogen to fibrin", "Fibrin converts thrombin to albumin", "Albumin converts EPO to fibrin", "Vitamin K converts red cells to platelets"],
    ["How does vitamin K contribute to hemostasis?", "It helps support production of several clotting factors", "It makes ABO antigens", "It causes red cells to carry oxygen", "It replaces platelets in the plug"]
  ],
  110: [
    ["Why can a person with hemophilia still form an initial platelet plug?", "The problem discussed is stabilizing that plug with clotting factors", "Platelets are the only cells missing", "The person always has excess fibrin", "Every clotting factor is present in excess"],
    ["Which chromosome does the father pass to his sons in this example?", "Y", "His X", "Both X and Y", "Neither X nor Y"]
  ],
  111: [
    ["Why might a patient receive donated red cells?", "To replace red cells lost during bleeding", "To change their inherited ABO type", "To replace antibodies made by B cells", "To increase their EPO directly"],
    ["Which components besides red cells can be donated or separated?", "Platelets and plasma", "Nerve cells and lymph nodes", "Skeletal muscle and bone marrow only", "Cartilage and fat"],
    ["What antigens are absent from O-negative red cells in the class chart?", "A, B, and Rh D", "Only A", "Only Rh D", "None"]
  ],
  112: [
    ["Why does an anti-A well clump if the red cells carry A antigen?", "The anti-A reagent binds its matching antigen", "Only cells without A antigen clump", "The reagent detects plasma albumin", "The sample is always Rh positive"]
  ],
  113: [
    ["Which four genotypes can AO × BO produce?", "AB, AO, BO, and OO", "AA, BB, AB, and OO", "AO and BO only", "AB and OO only"],
    ["What can anti-D do after it reaches a D-positive fetus?", "Damage fetal red cells", "Raise maternal platelet counts", "Change fetal ABO alleles", "Stop hemoglobin from carrying oxygen in the mother"]
  ],
  201: [
    ["Which liquid carries nutrients, waste, hormones, and proteins?", "Plasma", "Fibrin", "Packed red cells", "The buffy coat alone"],
    ["Which direction do arteries carry blood?", "Away from the heart", "Toward the heart", "Always toward the lungs", "Always toward the right atrium"],
    ["How wide is a typical red cell in the reel?", "About 7–8 µm", "About 70–80 µm", "About 1 mm", "About 7–8 mm"]
  ],
  202: [
    ["What should you match before deciding if a CBC number is abnormal?", "The same measurement and units in the reference column", "Any number with the closest digits", "The patient’s ABO type", "An unrelated patient’s result"],
    ["Which diagnosis is given for Betty’s class case?", "Iron-deficiency anemia", "Mononucleosis", "Allergies", "Leukemia"]
  ],
  203: [
    ["Which two red-cell measures were low in Freddy’s class case?", "Hemoglobin and hematocrit", "Total WBC count and platelets", "Antigen A and antigen D", "Lymphocytes and basophils"],
    ["Can Freddy’s low hemoglobin and hematocrit alone identify the parasite?", "No, the case needs additional clues or testing", "Yes, they identify malaria uniquely", "Yes, they determine the parasite species", "Yes, they show the blood type"]
  ],
  204: [
    ["What does the spleen do to aging red cells?", "Filters them out and helps recycle their iron", "Adds A and B antigens to all of them", "Converts them directly into platelets", "Sends them to carry more oxygen"],
    ["What is another name for the severe beta thalassemia in Ian’s case?", "Cooley’s anemia", "Von Willebrand disease", "AIDS", "Hemophilia B"]
  ],
  205: [
    ["What does histamine do in the reel?", "Promotes inflammation", "Carries oxygen", "Builds fibrin", "Signals red marrow to make red cells"],
    ["What does heparin do?", "Acts as an anticoagulant", "Becomes an antigen", "Stimulates marrow to make red cells", "Makes red cells carry oxygen"],
    ["What does a phagocyte do?", "Engulfs material", "Returns blood to the heart", "Becomes a fibrin strand", "Supplies red cells with their ABO type"],
    ["How do antigens and antibodies relate?", "Antibodies bind specific antigens", "Antigens and antibodies are the same thing", "Antibodies carry oxygen", "Antigens only occur inside platelets"]
  ],
  206: [
    ["What can too few functioning white cells lead to?", "Weaker defenses against infection", "An increase in oxygen delivery", "Stronger clotting", "A different ABO type"],
    ["Why can fatigue occur when healthy red cell production falls?", "Fewer red cells can lead to anemia", "Fewer red cells create more oxygen", "The platelet plug grows quickly", "The spleen stops filtering plasma proteins"],
    ["What are induction and consolidation trying to do, in order?", "Achieve remission, then target remaining leukemia cells", "Reduce fever, then determine Rh status", "Target remaining cells, then begin induction", "Create red cells, then form a platelet plug"],
    ["Why can chemotherapy suppress immunity?", "It can harm healthy cells as well as leukemia cells", "It causes blood type O", "It replaces all white cells with antibodies", "It activates every clotting factor"]
  ],
  207: [
    ["What are two roles from the globulin group?", "Transport and antibody function", "Red-cell oxygen binding and EPO release", "Vasospasm and bone formation", "Platelet production and ABO inheritance"],
    ["What is the difference between a thrombus and an embolus in the example?", "A thrombus forms at a site; a detached piece can travel as an embolus", "An embolus forms at a site and a thrombus always travels", "Both are names for an RBC", "Both are the same as a white-cell differential"]
  ],
  208: [
    ["What fraction of daughters are expected to be carriers with a carrier mother and unaffected father?", "Half", "None", "One quarter", "All"],
    ["If the first child of two recessive carriers is affected, what happens to the next child’s chances?", "They stay the same for each pregnancy", "They fall to zero", "They rise to 100%", "They become the same as the father’s genotype"]
  ],
  209: [
    ["What makes a unit of A red cells unsuitable for the B-positive recipient in the example?", "The A antigen on the donor’s red cells", "The recipient’s D antigen", "The presence of fibrinogen", "A high donor hematocrit"],
    ["Why can a blood service separate a donation?", "To give patients the component they need", "To change the donor’s inherited blood type", "To turn every unit into red cells", "To remove all platelets permanently from the donor"]
  ],
  210: [
    ["What happens to D-positive fetal red cells if maternal anti-D reaches them?", "They can be destroyed, causing hemolytic disease", "They turn D negative", "They become white cells", "They make maternal EPO"],
    ["What does sensitization mean in this example?", "The exposed pregnant person begins making anti-D", "The fetus stops carrying D", "The donor becomes type O", "The fetus makes a platelet plug"]
  ],
  211: [
    ["What class diagnosis is associated with Benny’s abnormal white cell findings?", "Leukemia", "Allergies", "Iron-deficiency anemia", "Hemophilia"],
    ["Which clue accompanied Penny’s anemia pattern?", "An enlarged spleen", "A runny nose and watery eyes", "An ABO mismatch in a typing well", "A normal red-cell panel"],
    ["Which white cell percentage was high in Jenny’s case?", "Eosinophils", "Neutrophils", "Monocytes", "Basophils"]
  ]
};

for (const reel of window.bloodReels) {
  for (const [q, a, ...wrong] of bloodMiniAdditions[reel.id] || []) {
    reel.questions.push({q, a, wrong});
  }
}

// Source reel IDs for the published final, in the same order as bloodExam.
window.bloodFinalSources = [
  [104,204], [101], [212], [201], [212], [102], [213], [213],
  [213], [213], [103,212], [201], [107,206], [106,205], [106,205], [205],
  [202,211], [203], [206], [214], [107,206], [107,206], [109,207], [109,207],
  [213], [214], [111], [215], [215], [113,210], [112,215], [112,215]
];

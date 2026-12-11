// Added questions check the remaining narrated teaching points, in reel order.
const bloodMiniAdditions = {
  101: [
    ["What are the top and bottom layers of a centrifuged sample?", "Plasma on top and packed red cells at the bottom", "Packed red cells on top and plasma at the bottom", "Buffy coat on top and plasma at the bottom", "Platelets on top and white cells at the bottom"],
    ["What property causes the sample to separate during centrifugation?", "Differences in density", "Differences in DNA sequence", "Differences in ABO type only", "Differences in heart rate"]
  ],
  102: [
    ["Where does oxygen first bind to hemoglobin in the route shown?", "The lungs", "Tissue capillaries", "Bone marrow", "The spleen"],
    ["How many oxygen molecules can one hemoglobin molecule carry?", "Up to four", "Only one", "Exactly eight", "None"],
    ["What does the thin-centered disc shape give a red cell?", "A large surface area relative to its volume", "A large nucleus", "The ability to make antibodies", "A fibrin mesh"],
    ["How does oxygen move from tissue capillaries into nearby cells?", "It leaves hemoglobin and diffuses into the cells", "Platelets carry it into the cells", "Red cells travel into each body cell", "It enters only after clotting"]
  ],
  103: [
    ["Why does making more red cells help when oxygen delivery is low?", "It increases the blood’s oxygen-carrying capacity", "It removes hemoglobin", "It reduces the amount of oxygen in the blood", "It converts plasma into platelets"],
    ["Why is the EPO loop called negative feedback?", "Improved oxygen delivery reduces the stimulus that started the response", "The kidneys never change their EPO output", "More red cells always increase EPO release", "EPO lowers oxygen delivery"]
  ],
  104: [
    ["Which name refers to severe beta thalassemia in Ian’s case?", "Cooley’s anemia", "Mononucleosis", "Hemophilia A", "Polycythemia"],
    ["What did reduced beta-globin production affect in Ian’s red cells?", "Hemoglobin", "Fibrinogen", "Antibody production", "Rh status"],
    ["Which observation led to Ian’s scan?", "A swollen abdomen", "A reaction in a typing well", "A fractured bone", "A blocked artery in his leg"],
    ["What does hypochromia describe in the reel?", "Red cells that look unusually pale", "White cells that clump in anti-D", "Platelets that are unusually large", "A high red-cell count"]
  ],
  105: [
    ["Under which condition can sickle hemoglobin form the fibers shown?", "Low oxygen", "High platelet count", "Excess plasma protein", "High blood calcium"],
    ["Besides blocking small vessels, what can happen to sickled cells?", "They can break down early", "They become white cells", "They turn into fibrin", "They begin to carry more oxygen"],
    ["What proportion is expected to have sickle cell disease when both parents are carriers?", "One in four", "None", "One in two", "All"],
    ["Which hemoglobin component is altered in sickle cell disease?", "Beta globin", "Fibrinogen", "Albumin", "Rh D"],
    ["What do A and S stand for in the reel’s simple cross?", "Usual allele and sickle allele", "Antibody and spleen", "Artery and serum", "Two platelet types"]
  ],
  106: [
    ["Which white blood cells help defend against parasites and can contribute to allergies?", "Eosinophils", "Monocytes", "Neutrophils", "Lymphocytes"],
    ["What can basophils release?", "Histamine and heparin", "EPO and hemoglobin", "Fibrin and thrombin", "Anti-A and anti-B only"],
    ["Which cells can present antigen in the reel’s examples?", "Dendritic cells", "Red blood cells", "Platelets", "Fibrin strands"],
    ["What is one role of T cells?", "Help coordinate immunity or kill affected cells", "Carry oxygen", "Become red blood cells", "Make the platelet plug"],
    ["What can a macrophage do after a monocyte becomes one?", "Engulf material", "Produce red cell antigens", "Carry most blood oxygen", "Weave a fibrin mesh"]
  ],
  107: [
    ["What does CBC stand for?", "Complete blood count", "Circulating blood clot", "Cell binding coefficient", "Capillary blood circulation"],
    ["What can the abnormal immature cells do in acute lymphoblastic leukemia?", "Crowd out healthy blood-cell production in marrow", "Increase red cell oxygen binding", "Turn platelets into plasma", "Change blood from A to B"],
    ["Which combination lists measurements from a CBC?", "Red cells, white cells, hemoglobin, hematocrit, and platelets", "Antigens A, B, and D only", "Heart rate, blood pressure, and body temperature", "EPO, vitamin K, and immunoglobulin alone"],
    ["Which two symptoms are given in Isla-Mae’s example?", "Persistent fever and easy bruising", "Watery eyes and a runny nose", "Fever and shaking chills without bruising", "Swollen ankles and joint pain"],
    ["What is maintenance meant to reduce?", "The chance that leukemia comes back", "The patient’s Rh antigen count", "The success of induction", "The time needed to type the blood"]
  ],
  108: [
    ["How is the virus that commonly causes mono usually spread?", "Through saliva", "By the Rh factor", "By platelet clumping", "Through an ABO mismatch"],
    ["Which symptom combination was described for mono?", "Fever, sore throat, and swollen lymph nodes", "Broken bone, rash, and low blood sugar", "Hearing loss and a missing pulse", "Easy bruising with no other symptoms"],
    ["Which everyday activity does the reel rule out as a way to transmit HIV?", "Shaking hands", "Sharing injection equipment", "Contact with infected blood through shared injection equipment", "Sharing a used needle"],
    ["What follows when HIV reduces the number of CD4 helper T cells?", "The body has more trouble coordinating immune responses", "Red cells can carry twice as much oxygen", "Platelets lose all clotting factors", "The liver produces more Rh antigens"]
  ],
  109: [
    ["What does vascular spasm do near a break?", "Temporarily reduces blood flow", "Increases blood flow", "Adds antigens to red cells", "Stops red cell production"],
    ["Which conversion makes the mesh that reinforces the platelet plug?", "Thrombin converts fibrinogen to fibrin", "Fibrin converts thrombin to albumin", "Albumin converts EPO to fibrin", "Vitamin K converts red cells to platelets"],
    ["How does vitamin K contribute to hemostasis?", "It helps support production of several clotting factors", "It makes ABO antigens", "It causes red cells to carry oxygen", "It replaces platelets in the plug"],
    ["What do the first platelets do after the vessel is damaged?", "Stick to the wall and recruit other platelets", "Release EPO into the vessel", "Convert plasma into red cells", "Make the vessel expand"]
  ],
  110: [
    ["Why can a person with hemophilia still form an initial platelet plug?", "The problem discussed is stabilizing that plug with clotting factors", "Platelets are the only cells missing", "The person always has excess fibrin", "Every clotting factor is present in excess"],
    ["Which chromosome does the father pass to his sons in this example?", "Y", "His X", "Both X and Y", "Neither X nor Y"],
    ["What does a carrier mother have in the reel’s model?", "One altered copy of the allele on an X chromosome", "Two altered Y chromosomes", "No X chromosomes", "Two altered copies on chromosome 12"]
  ],
  111: [
    ["Why might a patient receive donated red cells?", "To replace red cells lost during bleeding", "To change their inherited ABO type", "To replace antibodies made by B cells", "To increase their EPO directly"],
    ["Which components besides red cells can be donated or separated?", "Platelets and plasma", "Nerve cells and lymph nodes", "Skeletal muscle and bone marrow only", "Cartilage and fat"],
    ["What antigens are absent from O-negative red cells in the class chart?", "A, B, and Rh D", "Only A", "Only Rh D", "None"],
    ["Why do the universal donor and recipient rules here specify red-cell transfusion?", "They compare donor red-cell antigens with recipient antibodies", "They apply to every blood component in the same way", "They depend only on platelet count", "They depend only on plasma volume"]
  ],
  112: [
    ["Why does an anti-A well clump if the red cells carry A antigen?", "The anti-A reagent binds its matching antigen", "Only cells without A antigen clump", "The reagent detects plasma albumin", "The sample is always Rh positive"],
    ["What does clumping in the anti-D well tell you?", "The red cells carry D antigen and are Rh positive", "The sample must be type AB", "D antigen is absent", "The plasma contains only anti-A"]
  ],
  113: [
    ["Which four genotypes can AO × BO produce?", "AB, AO, BO, and OO", "AA, BB, AB, and OO", "AO and BO only", "AB and OO only"],
    ["What can anti-D do after it reaches a D-positive fetus?", "Damage fetal red cells", "Raise maternal platelet counts", "Change fetal ABO alleles", "Stop hemoglobin from carrying oxygen in the mother"],
    ["What is Rh sensitization in the example?", "An Rh-negative mother starts making anti-D after exposure to D-positive cells", "An Rh-positive fetus loses its D antigen", "An ABO antibody turns into an Rh antigen", "A donor produces more platelets"],
    ["Why does the class model require OO for type O?", "O is recessive to A and B", "O is dominant to A and B", "O is the same allele as Rh D", "O is present whenever A and B are both expressed"]
  ],
  201: [
    ["Which liquid carries nutrients, waste, hormones, and proteins?", "Plasma", "Fibrin", "Packed red cells", "The buffy coat alone"],
    ["Which direction do arteries carry blood?", "Away from the heart", "Toward the heart", "Always toward the lungs", "Always toward the right atrium"],
    ["How wide is a typical red cell in the reel?", "About 7–8 µm", "About 70–80 µm", "About 1 mm", "About 7–8 mm"],
    ["Which pair correctly matches a cell to its main job?", "Erythrocyte—oxygen transport; leukocyte—defense", "Erythrocyte—defense; leukocyte—oxygen transport", "Platelet—oxygen transport; RBC—antibodies", "Leukocyte—platelet plug; erythrocyte—defense"],
    ["What does the biconcave shape help a red cell do in narrow capillaries?", "Deform so it can pass through", "Grow a second nucleus", "Make its own clotting factors", "Turn into a platelet"]
  ],
  202: [
    ["What should you match before deciding if a CBC number is abnormal?", "The same measurement and units in the reference column", "Any number with the closest digits", "The patient’s ABO type", "An unrelated patient’s result"],
    ["Which diagnosis is given for Betty’s class case?", "Iron-deficiency anemia", "Mononucleosis", "Allergies", "Leukemia"],
    ["What can the low red-cell and hemoglobin results establish from the CBC alone?", "They show an anemia pattern; identifying the cause needs other information", "They prove iron deficiency for every patient", "They identify the patient’s blood type", "They show the bone marrow contains leukemia"]
  ],
  203: [
    ["Which two red-cell measures were low in Freddy’s class case?", "Hemoglobin and hematocrit", "Total WBC count and platelets", "Antigen A and antigen D", "Lymphocytes and basophils"],
    ["Can Freddy’s low hemoglobin and hematocrit alone identify the parasite?", "No, the case needs additional clues or testing", "Yes, they identify malaria uniquely", "Yes, they determine the parasite species", "Yes, they show the blood type"],
    ["Which diagnosis fits Teddy’s combination of raised lymphocyte percentage, sore throat, and swollen lymph nodes?", "Mononucleosis", "Hemophilia", "Rh incompatibility", "Beta thalassemia"],
    ["Which diagnosis is given for the example with intermittent fever and shaking chills?", "Malaria", "Iron-deficiency anemia", "Hemophilia", "Von Willebrand disease"]
  ],
  204: [
    ["What does the spleen do to aging red cells?", "Filters them out and helps recycle their iron", "Adds A and B antigens to all of them", "Converts them directly into platelets", "Sends them to carry more oxygen"],
    ["What is another name for the severe beta thalassemia in Ian’s case?", "Cooley’s anemia", "Von Willebrand disease", "AIDS", "Hemophilia B"],
    ["In addition to removing aging red cells, what does the spleen help do?", "Recycle iron and support antibody responses", "Make EPO and determine ABO group", "Convert fibrin into fibrinogen", "Carry oxygen directly to tissues"]
  ],
  205: [
    ["What does histamine do in the reel?", "Promotes inflammation", "Carries oxygen", "Builds fibrin", "Signals red marrow to make red cells"],
    ["What does heparin do?", "Acts as an anticoagulant", "Becomes an antigen", "Stimulates marrow to make red cells", "Makes red cells carry oxygen"],
    ["What does a phagocyte do?", "Engulfs material", "Returns blood to the heart", "Becomes a fibrin strand", "Supplies red cells with their ABO type"],
    ["How do antigens and antibodies relate?", "Antibodies bind specific antigens", "Antigens and antibodies are the same thing", "Antibodies carry oxygen", "Antigens only occur inside platelets"],
    ["Which group lists only granulocytes?", "Neutrophils, eosinophils, and basophils", "Monocytes and lymphocytes", "Erythrocytes and platelets", "B cells and T cells"],
    ["What can monocytes become when they enter tissues?", "Macrophages", "Platelets", "Red cells", "Fibrin strands"]
  ],
  206: [
    ["What can too few functioning white cells lead to?", "Weaker defenses against infection", "An increase in oxygen delivery", "Stronger clotting", "A different ABO type"],
    ["Why can fatigue occur when healthy red cell production falls?", "Fewer red cells can lead to anemia", "Fewer red cells create more oxygen", "The platelet plug grows quickly", "The spleen stops filtering plasma proteins"],
    ["What are induction and consolidation trying to do, in order?", "Achieve remission, then target remaining leukemia cells", "Reduce fever, then determine Rh status", "Target remaining cells, then begin induction", "Create red cells, then form a platelet plug"],
    ["Why can chemotherapy suppress immunity?", "It can harm healthy cells as well as leukemia cells", "It causes blood type O", "It replaces all white cells with antibodies", "It activates every clotting factor"],
    ["Which process explains the shortage of healthy cells in Isla-Mae’s case?", "Immature lymphoid cells multiply and interfere with normal marrow production", "Platelets bind all available oxygen", "All mature red cells begin making antibodies", "The kidneys stop making every clotting factor"]
  ],
  207: [
    ["What are two roles from the globulin group?", "Transport and antibody function", "Red-cell oxygen binding and EPO release", "Vasospasm and bone formation", "Platelet production and ABO inheritance"],
    ["What is the difference between a thrombus and an embolus in the example?", "A thrombus forms at a site; a detached piece can travel as an embolus", "An embolus forms at a site and a thrombus always travels", "Both are names for an RBC", "Both are the same as a white-cell differential"],
    ["Which three steps occur in order after a vessel injury?", "Vessel spasm → platelet plug → fibrin stabilization", "Fibrin stabilization → vessel spasm → platelet plug", "Platelet plug → red cell production → vessel spasm", "Vessel spasm → EPO production → fibrin stabilization"],
    ["Where does vitamin K support the production of several clotting factors?", "The liver", "Mature red cells", "The heart valves", "Plasma antibodies"]
  ],
  208: [
    ["What fraction of daughters are expected to be carriers with a carrier mother and unaffected father?", "Half", "None", "One quarter", "All"],
    ["If the first child of two recessive carriers is affected, what happens to the next child’s chances?", "They stay the same for each pregnancy", "They fall to zero", "They rise to 100%", "They become the same as the father’s genotype"],
    ["For the recessive Aa × Aa example, which breakdown appears in the Punnett square?", "One unaffected noncarrier, two carriers, and one affected", "Four carriers", "Two unaffected noncarriers and two affected", "One carrier and three affected"],
    ["Why do the sons in the hemophilia cross get their X from the mother?", "The father passes a Y to each son", "The father passes both his X and Y to each son", "The son gets no sex chromosome from the father", "A son gets both X chromosomes from his mother"]
  ],
  209: [
    ["What makes a unit of A red cells unsuitable for the B-positive recipient in the example?", "The A antigen on the donor’s red cells", "The recipient’s D antigen", "The presence of fibrinogen", "A high donor hematocrit"],
    ["Why can a blood service separate a donation?", "To give patients the component they need", "To change the donor’s inherited blood type", "To turn every unit into red cells", "To remove all platelets permanently from the donor"],
    ["Which list gives all the compatible packed red-cell donors shown for the B-positive recipient?", "B positive, B negative, O positive, and O negative", "A positive, A negative, B positive, and B negative", "AB positive and AB negative only", "B positive only"],
    ["Why are donations screened before the components are used?", "To test for bloodborne infections", "To change the ABO type", "To measure the donor’s EPO response to altitude", "To turn plasma into red cells"]
  ],
  210: [
    ["What happens to D-positive fetal red cells if maternal anti-D reaches them?", "They can be destroyed, causing hemolytic disease", "They turn D negative", "They become white cells", "They make maternal EPO"],
    ["What does sensitization mean in this example?", "The exposed pregnant person begins making anti-D", "The fetus stops carrying D", "The donor becomes type O", "The fetus makes a platelet plug"],
    ["When can D-positive fetal cells enter a D-negative parent’s circulation in the example?", "Especially around delivery", "Only before a pregnancy starts", "Only after the child starts school", "Never during or around pregnancy"],
    ["Who is the prevention example for?", "A D-negative pregnant person who has not yet been sensitized", "A D-positive donor who wants to change blood type", "A fetus whose ABO type is AB", "Any recipient with an O-negative donor"]
  ],
  211: [
    ["What class diagnosis is associated with Benny’s abnormal white cell findings?", "Leukemia", "Allergies", "Iron-deficiency anemia", "Hemophilia"],
    ["Which clue accompanied Penny’s anemia pattern?", "An enlarged spleen", "A runny nose and watery eyes", "An ABO mismatch in a typing well", "A normal red-cell panel"],
    ["Which white cell percentage was high in Jenny’s case?", "Eosinophils", "Neutrophils", "Monocytes", "Basophils"],
    ["What does Benny’s example ask you to compare besides the total WBC count?", "The white-cell differential", "The ABO typing reagents", "The platelet plug’s size", "The mother’s Rh factor"]
  ],
  212: [
    ["Can a high hematocrit by itself prove the sample has produced extra red cells?", "No, losing plasma can also raise the percentage", "Yes, every high reading is caused by new red cells", "Yes, provided white cells have nuclei", "No, high hematocrit only measures platelets"]
  ],
  213: [
    ["In the beta-thalassemia example bb × Bb, is any child expected to have two usual copies?", "No, the bb parent always contributes b", "Yes, all children have two usual copies", "Yes, two of the four boxes are BB", "Yes, one box is BB"]
  ],
  214: [
    ["Which cells does HIV target in this reel?", "CD4 helper T cells", "Mature red cells", "Platelets", "Bone cells"],
    ["What can happen to a whole-blood donation after it is collected?", "It can be separated into components", "It must always be given as one intact unit", "It is always used to determine the patient’s Rh type", "The red cells are always returned to the donor"]
  ],
  215: [
    ["Which well pattern indicates AB negative in the example?", "Anti-A and anti-B clump; anti-D stays smooth", "All three wells clump", "Only anti-D clumps", "All three wells stay smooth"]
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

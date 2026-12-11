window.bloodGuide = [
  ["Blood and hematocrit", [
    "Blood ≈ 55% plasma + 45% formed elements. A spun sample layers plasma → buffy coat (white cells + platelets) → packed red cells.",
    "Plasma is mostly water. It carries dissolved substances. Erythrocytes (red cells) carry oxygen, leukocytes (white cells) defend, and thrombocytes (platelets) are clotting fragments.",
    "Hematocrit = packed red-cell height ÷ total sample height × 100. Example: 18 ÷ 40 × 100 = 45%. Low can support anemia. High can mean more red cells (polycythemia) or less plasma. Very high → thicker blood."
  ]],
  ["Red cells, oxygen, and EPO", [
    "Mature red cells are flexible, biconcave, ~7–8 µm wide, and lack nuclei. White cells supply most nuclear DNA in a blood sample.",
    "Oxyhemoglobin binds O₂ (up to four molecules per hemoglobin). Deoxyhemoglobin has released O₂. Blood is bright red with more oxygen and dark red with less. Skin and light make veins look blue.",
    "Arteries go away from the heart. Veins return. Capillaries exchange materials. Pulmonary artery → lungs with oxygen-poor blood. Pulmonary veins → heart with oxygen-rich blood.",
    "Low oxygen delivery (e.g., altitude) → kidneys release EPO → red marrow makes more red cells → oxygen delivery improves → EPO drops. Added EPO can raise hematocrit."
  ]],
  ["Ian, thalassemia, and sickle cell", [
    "Ian: enlarged spleen (splenomegaly) + small, pale cells (hypochromia) → reduced beta globin and anemia. Severe beta thalassemia = Cooley’s anemia.",
    "Spleen filters blood, removes aging red cells, recycles iron, and helps antibody responses.",
    "Sickle hemoglobin forms fibers at low oxygen → stiff, curved cells that can block vessels or break down early. AS = trait. SS = disease."
  ]],
  ["CBC and case clues", [
    "CBC = complete blood count: red cells, white cells, hemoglobin, hematocrit, platelets. Differential = each white-cell type’s share. Total WBC can be normal with an abnormal differential.",
    "Match each result to its own range. Example: RBC 2.9 million/µL (3.5–5.5) and Hb 9 g/dL (13–18) are both low → anemia pattern. Use symptoms and other tests to identify the cause. Low platelets can explain bruising.",
    "Cases: Betty = iron-deficiency anemia. Teddy = mono. Freddy = malaria. Benny = leukemia. Penny = sickle cell disease. Jenny = allergies."
  ]],
  ["White cells and viruses", [
    "Granulocytes: neutrophils engulf microbes early, eosinophils fight parasites and respond in allergies, basophils release histamine (inflammation) and heparin (anticoagulant).",
    "Agranulocytes: monocytes can become macrophages (engulf material), and lymphocytes include B and T cells. B cells → plasma cells → antibodies that bind specific antigens. Dendritic cells present antigen to T cells.",
    "EBV commonly causes mono and spreads through saliva. HIV targets CD4 helper T cells and can spread through infected blood. AIDS = advanced HIV infection. Opportunistic infections exploit weak defenses."
  ]],
  ["Isla-Mae and ALL", [
    "Persistent fever + bruising → marrow biopsy helped confirm acute lymphoblastic leukemia (ALL). Immature cells crowd marrow → fewer working WBCs (infection), RBCs (fatigue), and platelets (bruising).",
    "Induction → remission. Consolidation → targets remaining leukemia cells. Maintenance → reduces relapse. Chemo can harm healthy cells. Remission and long-term survival are possible, with outcomes varying by case and treatment response. Other options include stem-cell transplant and immunotherapy."
  ]],
  ["Plasma proteins and hemostasis", [
    "Albumin retains fluid in circulation. Globulins include transport proteins and antibodies. Fibrinogen is soluble.",
    "Vessel constriction → temporary platelet plug → thrombin converts fibrinogen to fibrin → mesh stabilizes plug. Vitamin K helps make clotting factors. Newborn vitamin K prevents deficiency bleeding.",
    "Thrombus = clot at its formation site. Embolus = material traveling in blood, such as a detached clot fragment."
  ]],
  ["Inheritance crosses", [
    "Sickle cell (recessive model): Aa × Aa → 25% affected, 50% carriers. aa × Aa → 50% each. Aa × AA → 50% carriers, 0% affected. Same odds each pregnancy.",
    "Beta thalassemia worksheet: Bb mild, bb severe. bb × Bb → half mild, half severe.",
    "Von Willebrand dominant model: DD and Dd affected. dd unaffected. Dd × dd → 50% affected. Dd × Dd → 75% affected.",
    "Hemophilia (X-linked): carrier mother + unaffected father → half of sons affected, half of daughters carriers. Father gives X to daughters, Y to sons. Affected father + mother with two usual alleles → all daughters are carriers."
  ]],
  ["ABO, Rh, and transfusion", [
    "Type → red-cell antigens / plasma ABO antibodies. A → A / anti-B. B → B / anti-A. AB → both / neither. O → neither / both.",
    "Clumps in anti-A, anti-B, or anti-D → matching antigen is present. Example: anti-A + anti-B clump, anti-D smooth → AB−. B− red cells are one compatible option.",
    "RBC transfusion: recipient antibodies can attack donor antigens. O− lacks A, B, and D (universal RBC donor). AB+ is the universal RBC recipient in the class chart.",
    "A and B are codominant. O is recessive. AB child needs A from one parent and B from the other. OO × AB → AO or BO (type A or B).",
    "Rh− parent exposed to Rh+ fetal cells → may make anti-D (sensitization). Anti-D can cross the placenta and destroy Rh+ fetal red cells. Rh immune globulin helps prevent sensitization.",
    "Whole-blood donation ≈ one pint. Plasma donation collects plasma and returns red cells. Components help replace blood loss or treat anemia and other specific needs."
  ]]
];

// [Teacher objective(s), prompt, correct answer, distractors, feedback]
window.bloodExam = [
 ["1", "A child has an enlarged spleen and small, pale red cells tied to reduced beta-globin production. Which diagnosis best fits Ian’s class case?", "Beta thalassemia", ["Hemophilia", "Infectious mono", "Rh sensitization"], "Reduced beta globin and hypochromia fit Ian’s beta-thalassemia case."],
 ["2", "A centrifuged blood column is 50 mm tall and its packed red cell layer is 15 mm. What is the hematocrit?", "30%", ["15%", "35%", "70%"], "15 ÷ 50 × 100 = 30%. The numerator is the packed red cell layer."],
 ["2", "A sample has a hematocrit above the worksheet range. What can you conclude from that result alone?", "The fraction occupied by red cells is high", ["The patient definitively has leukemia", "The person has too few red cells", "The person has type AB blood"], "A high hematocrit can reflect increased red cell mass or decreased plasma volume."],
 ["3", "A blood sample contains biconcave oxygen-carrying cells, immune cells, and small clotting fragments. Which names match in order?", "Erythrocytes, leukocytes, thrombocytes", ["Leukocytes, erythrocytes, thrombocytes", "Thrombocytes, leukocytes, erythrocytes", "Erythrocytes, thrombocytes, leukocytes"], "Red cells carry oxygen, white cells defend, and platelets participate in clotting."],
 ["4", "Why does intact whole blood contain usable nuclear DNA even though mature red cells lack nuclei?", "Leukocytes have nuclei", ["Hemoglobin contains nuclear DNA", "Fibrin carries chromosomes", "Mature red cells have extra nuclei"], "White cells supply nuclear DNA in a typical blood sample."],
 ["4", "Which comparison correctly connects red cell form and function?", "The biconcave shape increases surface area for exchange", ["Fibrin inside red cells carries oxygen", "Platelets give red cells their biconcave shape", "Sickling increases red cell flexibility"], "The thin center and biconcave shape aid gas exchange and flexibility."],
 ["5", "In the worksheet’s dominant von Willebrand model, an affected heterozygote has children with an unaffected partner. What fraction are expected to be affected?", "1/2", ["0", "1/4", "All"], "Dd × dd produces two Dd and two dd boxes."],
 ["5", "Two affected heterozygotes are crossed in the dominant worksheet model. What fraction are unaffected?", "1/4", ["0", "1/2", "3/4"], "Only the dd box is unaffected in Dd × Dd."],
 ["5", "One parent has sickle cell disease (aa) and the other is a carrier (Aa). What fraction are expected to have the disease?", "1/2", ["0", "1/4", "All"], "The aa parent always contributes a. The carrier contributes a in half the boxes."],
 ["5", "Using the worksheet’s model, what does a severe beta-thalassemia parent (bb) crossed with a mildly affected parent (Bb) predict?", "Half mild and half severe", ["All unaffected", "All mild", "One-quarter severe and three-quarters unaffected"], "The bb parent always contributes b. The other contributes B or b with equal probability."],
 ["6", "A person moves to high altitude and initially delivers less oxygen to tissues. Which sequence matches the feedback loop?", "Kidneys release EPO → marrow makes more red cells", ["Marrow releases EPO → kidneys make platelets", "Kidneys suppress EPO → red cells increase", "Platelets release EPO → plasma decreases"], "Low oxygen delivery stimulates the kidneys to release EPO, which acts on red marrow."],
 ["7", "Which route and oxygen description are correct?", "Right heart → pulmonary artery → lungs → pulmonary vein", ["Right heart → pulmonary vein → lungs → pulmonary artery", "Lungs → vena cava → right heart → aorta", "Left heart → pulmonary vein → lungs → vena cava"], "Pulmonary arteries go away from the heart toward the lungs. Pulmonary veins return oxygen-rich blood."],
 ["8", "What explains the combination of frequent illness, fatigue, and bruising in the ALL class case?", "Abnormal immature cells disrupt production of healthy blood cells", ["Platelets destroy circulating hemoglobin", "Red cells become antibodies", "All blood groups become incompatible"], "Marrow crowding can decrease healthy leukocytes, erythrocytes, and platelets."],
 ["9", "A differential shows an increase in the granulocytes associated with both allergies and some parasitic infections. Which cells are these?", "Eosinophils", ["Neutrophils", "Monocytes", "Lymphocytes"], "Eosinophils are granulocytes involved in allergic responses and parasite defense."],
 ["9,10", "Which pair is associated with basophils and inflammation in the class notes?", "Histamine and heparin", ["Hemoglobin and fibrin", "EPO and vitamin K", "Albumin and thrombin"], "Histamine promotes inflammation. Heparin has anticoagulant activity."],
 ["10", "An immune cell displays a piece of a pathogen for a T cell to recognize. What is the displayed target?", "An antigen", ["An antibody", "A platelet", "An embolus"], "An antigen is a target recognized by the immune system. Antibodies are proteins that bind antigens."],
 ["11", "Practice CBC: RBC 2.9 million/µL (range 3.5–5.5), Hb 9 g/dL (13–18), Hct 31% (45–52), WBC 7 K/µL (4.5–11), platelets 215 K/µL (150–400). Which pattern stands out?", "Low red cell measures consistent with anemia", ["Isolated low platelets", "Elevated total WBC count", "All measurements in range"], "RBC, hemoglobin, and hematocrit are low. The given WBC and platelet counts are in range."],
 ["11", "Practice CBC: total WBC 8 K/µL (range 4.5–11) and lymphocytes 65% (20–40), with sore throat and swollen lymph nodes. Which class case pattern does this resemble?", "Teddy’s mononucleosis case", ["Betty’s iron-deficiency case", "Jenny’s allergy case", "The normal reference sample"], "The normal total does not hide the high lymphocyte percentage. The symptoms match Teddy’s class case."],
 ["11", "Platelets are 70 K/µL (worksheet range 150–400), while the red cell measures are in range. Which symptom is most directly explained by that result?", "Easy bruising", ["A change from type O to type A", "More oxygen delivery", "Increased blood thickness from too many red cells"], "With fewer platelets, forming a temporary plug can be harder."],
 ["12", "A patient has advanced immune suppression after HIV infection and develops an infection that usually is controlled by healthy defenses. What is the second infection called?", "An opportunistic infection", ["An antigen mismatch", "A thrombus", "Splenomegaly"], "HIV damages immune defenses. AIDS is the advanced stage, when opportunistic infections can become a major concern."],
 ["13", "After induction, the patient is in remission. Why does the class treatment sequence continue with consolidation?", "To target remaining leukemia cells", ["To determine ABO type", "To produce a temporary platelet plug", "To measure hematocrit"], "Consolidation follows induction and aims to eliminate residual disease before maintenance."],
 ["13", "What do remission and maintenance tell you about outcomes in the class ALL case?", "Remission is possible and continued therapy helps reduce relapse", ["Remission means relapse is impossible", "Maintenance begins before induction", "Outcome can be predicted from ABO type"], "Treatment can lead to remission. Maintenance helps reduce relapse risk, and individual outcomes vary."],
 ["14", "A platelet plug has formed but is not yet stable. Which next event strengthens it?", "Thrombin converts fibrinogen into fibrin strands", ["Albumin dissolves the plug", "EPO converts platelets into red cells", "Antibodies replace fibrinogen"], "Fibrin forms the mesh that stabilizes the platelet plug."],
 ["14", "What links vitamin K to clotting in the guided notes?", "It helps the body make several clotting factors", ["It supplies A antigens to red cells", "It is the precursor of hemoglobin", "It directly replaces platelets"], "Vitamin K is needed for several clotting factors. Deficiency can increase bleeding risk."],
 ["15", "An affected father and a mother with two usual X alleles have children. What does the class X-linked recessive model predict?", "All daughters are carriers and no sons inherit the father’s affected X", ["All sons inherit the affected X", "Half of all daughters are affected", "No daughter receives the father’s X"], "The father gives his X to daughters and his Y to sons. The mother supplies a usual X."],
 ["16", "A donation machine collects plasma and returns the red cells. Which donation process does this describe?", "Plasma donation", ["A whole-blood draw with no return", "ABO typing", "A bone marrow biopsy"], "Plasma collection can separate the plasma and return red cells. A typical whole-blood donation takes about one pint."],
 ["17", "Why is O-negative the universal red-cell donor in the classroom chart?", "The donated red cells lack A, B, and Rh D antigens", ["Its plasma lacks all antibodies", "Its red cells carry both A and B antigens", "Its plasma has no clotting proteins"], "The classroom rule is about red-cell surface antigens, so it does not apply to all blood components."],
 ["18", "In the class ABO model, a type O parent and a type AB parent have a child. Which phenotypes are possible?", "A or B", ["AB or O", "Only AB", "A, B, AB, or O"], "OO can only contribute O. AB contributes A or B, giving AO or BO."],
 ["18", "A child is type AB. Which parental phenotype pairing is impossible in the classroom model?", "O and AB", ["A and B", "AB and A", "AB and AB"], "A type O parent can only pass O. An AB child needs one A allele and one B allele."],
 ["19", "Why can a previously sensitized Rh-negative mother’s anti-D matter in an Rh-positive pregnancy?", "Anti-D can cross the placenta and damage fetal red cells", ["Fetal anti-D blocks maternal EPO", "Fetal platelets convert into antibodies", "D antigen prevents the mother from forming platelets"], "Maternal anti-D can bind D-positive fetal red cells, leading to hemolytic disease."],
 ["20", "An unknown recipient’s red cells clump with anti-A and anti-B but not anti-D. Which packed red-cell donor from these options fits the classroom chart?", "B negative", ["AB positive", "O positive", "A positive"], "The recipient is AB negative. AB permits A, B, AB, or O ABO red cells, but the only D-negative option listed is B negative."],
 ["20", "Red cells are smooth in anti-A and anti-D but clump in anti-B. Which antibodies are expected in the person’s plasma in the classroom ABO table?", "Anti-A", ["Anti-B", "Both anti-A and anti-B", "Neither anti-A nor anti-B"], "The wells indicate B negative. Type B red cells carry B antigen, and type B plasma normally has anti-A."],
];

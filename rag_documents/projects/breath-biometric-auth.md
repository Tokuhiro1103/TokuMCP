# Breath Sound Biometric Authentication: Toku's Master's Research at QUT

## Research Questions of the Breath Sound Authentication Study

For IFN712 Research in IT Practice in his Master of Information Technology at Queensland University of Technology (QUT), Toku researched whether people can be identified by the sound of their breathing recorded on a smartphone (2025). He chose the topic after comparing more than ten candidate topics, and narrowed four initial research questions down to two:

- RQ1: How do smartphone microphone placement and angle affect breathing-sound authentication, and can placement-robust modelling recover accuracy?
- RQ2: Which noise conditions degrade performance most, and can noise-aware training keep accuracy acceptable under everyday sounds?

## Data and Method of the Breath Sound Authentication Study

Six participants recorded nasal breathing at four distances (3, 5, 10 and 20 cm) and three angles (0, 15 and 30 degrees), three times each. Toku re-recorded the whole dataset with these distances after an earlier round with different distances, and discarded the old data. Five real recorded noises (bus, classroom, fan, fast-food restaurant, radio) were mixed in at several levels.

The pipeline is a set of Python command-line scripts: audio at 16 kHz, MFCC features with their deltas (to capture change over time), summarised with statistics because recordings had different lengths. With 336 features and only about 175 samples, he chose Random Forest (no scaling needed, resistant to overfitting, and its feature importances support feature selection) and reduced the features to 60.

## Results and Limitations of the Breath Sound Authentication Study

Speaker identification reached about 97% accuracy on clean recordings and about 86% with noise mixed in. Distance could be estimated well (R-squared about 0.95 on clean data). The model coped well with steady noise such as a bus or a radio but was weakest in environments with human voices, such as a classroom or a restaurant. Training with mixed noise also worked as data augmentation.

Toku states the limitations himself: no cross-validation (a single train/test split, so results depend on the split), very small test sets for some conditions, the recording device per participant was not recorded, and some classes were imbalanced after preprocessing.

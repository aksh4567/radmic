import numpy as np
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Activation, Dropout
from tensorflow.keras.optimizers import Adam

# Define image dimensions and batch size
img_width, img_height = 128, 128
batch_size = 32

# Define data generators for grayscale and RGB images
train_datagen_greyscale = ImageDataGenerator(
    rescale=1./255,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True)

train_datagen_rgb = ImageDataGenerator(
    rescale=1./255,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True)

validation_datagen_greyscale = ImageDataGenerator(rescale=1./255)
validation_datagen_rgb = ImageDataGenerator(rescale=1./255)

# Set up data generators for grayscale images
train_generator_greyscale = train_datagen_greyscale.flow_from_directory(
    'C:\\Users\\dell\\Downloads\\SIH1606(1)\\data\\train\\greyscale data',
    target_size=(img_width, img_height),
    batch_size=batch_size,
    class_mode='binary',
    color_mode='grayscale')

# Set up data generators for RGB images
train_generator_rgb = train_datagen_rgb.flow_from_directory(
    'C:\\Users\\dell\\Downloads\\SIH1606(1)\\data\\train\\rgb data',
    target_size=(img_width, img_height),
    batch_size=batch_size,
    class_mode='binary',
    color_mode='rgb')

# Define a combined generator function
def combined_generator(generator_greyscale, generator_rgb):
    while True:
        batch_greyscale = next(generator_greyscale)
        batch_rgb = next(generator_rgb)
        
        # Convert grayscale images to RGB by duplicating the single channel
        batch_greyscale_images = np.concatenate([batch_greyscale[0]] * 3, axis=-1)
        
        # Combine the batches
        combined_images = np.concatenate((batch_greyscale_images, batch_rgb[0]), axis=0)
        combined_labels = np.concatenate((batch_greyscale[1], batch_rgb[1]), axis=0)
        
        yield combined_images, combined_labels

# Set up data generators for validation images
validation_generator_greyscale = validation_datagen_greyscale.flow_from_directory(
    'C:\\Users\\dell\\Downloads\\SIH1606(1)\\data\\validation\\greyscale data',
    target_size=(img_width, img_height),
    batch_size=batch_size,
    class_mode='binary',
    color_mode='grayscale')

validation_generator_rgb = validation_datagen_rgb.flow_from_directory(
    'C:\\Users\\dell\\Downloads\\SIH1606(1)\\data\\validation\\rgb data',
    target_size=(img_width, img_height),
    batch_size=batch_size,
    class_mode='binary',
    color_mode='rgb')

# Define a combined validation generator function
def combined_validation_generator(generator_greyscale, generator_rgb):
    while True:
        batch_greyscale = next(generator_greyscale)
        batch_rgb = next(generator_rgb)
        
        # Convert grayscale images to RGB by duplicating the single channel
        batch_greyscale_images = np.concatenate([batch_greyscale[0]] * 3, axis=-1)
        
        # Combine the batches
        combined_images = np.concatenate((batch_greyscale_images, batch_rgb[0]), axis=0)
        combined_labels = np.concatenate((batch_greyscale[1], batch_rgb[1]), axis=0)
        
        yield combined_images, combined_labels

# Determine the number of channels (default to RGB)
num_channels = 3

# Define the model
model = Sequential()
model.add(Conv2D(32, (3, 3), input_shape=(img_width, img_height, num_channels)))
model.add(Activation('relu'))
model.add(MaxPooling2D(pool_size=(2, 2)))

model.add(Conv2D(32, (3, 3)))
model.add(Activation('relu'))
model.add(MaxPooling2D(pool_size=(2, 2)))

model.add(Conv2D(64, (3, 3)))
model.add(Activation('relu'))
model.add(MaxPooling2D(pool_size=(2, 2)))

model.add(Flatten())
model.add(Dense(64))
model.add(Activation('relu'))
model.add(Dropout(0.5))
model.add(Dense(1))
model.add(Activation('sigmoid'))

model.compile(optimizer=Adam(),
              loss='binary_crossentropy',
              metrics=['accuracy'])

# Combine generators
train_generator = combined_generator(train_generator_greyscale, train_generator_rgb)
validation_generator = combined_validation_generator(validation_generator_greyscale, validation_generator_rgb)

# Calculate steps per epoch and validation steps
steps_per_epoch = (train_generator_greyscale.samples + train_generator_rgb.samples) // batch_size
validation_steps = (validation_generator_greyscale.samples + validation_generator_rgb.samples) // batch_size

# Train the model
history = model.fit(
    train_generator,
    steps_per_epoch=steps_per_epoch,
    epochs=50,
    validation_data=validation_generator,
    validation_steps=validation_steps)

# Evaluate the model
model.evaluate(validation_generator, steps=validation_steps)

# Save the model
model.save("C:\\Users\\dell\\Downloads\\SIH1606(1)\\trained_model.h5")


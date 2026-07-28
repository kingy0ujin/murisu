from tensorflow.keras.models import load_model
from tensorflow.keras.layers import InputLayer
from tensorflow.keras.preprocessing.sequence import pad_sequences
import pickle
import numpy as np


_original_input_layer_init = InputLayer.__init__


def _compat_input_layer_init(
    self,
    input_shape=None,
    batch_size=None,
    dtype=None,
    input_tensor=None,
    sparse=None,
    name=None,
    ragged=None,
    type_spec=None,
    **kwargs,
):
    legacy_shape = kwargs.pop('batch_shape', None)
    if legacy_shape is None:
        legacy_shape = kwargs.pop('batch_input_shape', None)

    if legacy_shape is not None and input_shape is None and batch_size is None:
        legacy_shape = tuple(legacy_shape)
        if len(legacy_shape) > 1:
            batch_size = legacy_shape[0]
            input_shape = legacy_shape[1:]

    return _original_input_layer_init(
        self,
        input_shape=input_shape,
        batch_size=batch_size,
        dtype=dtype,
        input_tensor=input_tensor,
        sparse=sparse,
        name=name,
        ragged=ragged,
        type_spec=type_spec,
        **kwargs,
    )


InputLayer.__init__ = _compat_input_layer_init

# 모델 로딩
loaded_aspect_model = load_model('model/best_model_aspect.h5', compile=False)
loaded_sentiment_model = load_model('model/best_model_polarity.h5', compile=False)

# 토크나이저, 라벨 인코더 로딩
with open('model/aspect_tokenizer.pickle', 'rb') as f:
    aspect_tokenizer = pickle.load(f)
with open('model/aspect_label_encoder.pickle', 'rb') as f:
    aspect_label_encoder = pickle.load(f)
with open('model/sentiment_tokenizer.pickle', 'rb') as f:
    sentiment_tokenizer = pickle.load(f)
with open('model/sentiment_label_encoder.pickle', 'rb') as f:
    sentiment_label_encoder = pickle.load(f)

max_len = 10  # 학습 시 사용한 시퀀스 길이랑 맞춰줘야 함


def analyze_reviews(reviews):
    all_positive = 0
    all_negative = 0
    result_dict = {}

    # === 1. 전체 시퀀스 변환 (aspect & sentiment)
    aspect_seq = aspect_tokenizer.texts_to_sequences(reviews)
    aspect_pad = pad_sequences(aspect_seq, maxlen=max_len)

    sentiment_seq = sentiment_tokenizer.texts_to_sequences(reviews)
    sentiment_pad = pad_sequences(sentiment_seq, maxlen=max_len)

    # === 2. 모델 예측 (배치 처리)
    aspect_preds = loaded_aspect_model.predict(aspect_pad, verbose=0)
    sentiment_preds = loaded_sentiment_model.predict(sentiment_pad, verbose=0)

    # === 3. 후처리
    aspect_labels = aspect_label_encoder.inverse_transform(np.argmax(aspect_preds, axis=1))
    sentiment_labels = sentiment_label_encoder.inverse_transform(np.argmax(sentiment_preds, axis=1))

    for aspect, sentiment in zip(aspect_labels, sentiment_labels):
        if aspect not in result_dict:
            result_dict[aspect] = {'positive': 0, 'negative': 0}
        
        if sentiment == '1':
            result_dict[aspect]['positive'] += 1
            all_positive += 1
        else:
            result_dict[aspect]['negative'] += 1
            all_negative += 1

    total_reviews = all_positive + all_negative
    if total_reviews > 0:
        positive_ratio = round((all_positive / total_reviews) * 100)
        overall = {
            'positive': positive_ratio,
            'negative': 100 - positive_ratio  # 총합이 100 되도록 보정
        }
    else:
        overall = {'positive': 0, 'negative': 0}

    for aspect in result_dict:
        total = result_dict[aspect]['positive'] + result_dict[aspect]['negative']
        if total > 0:
            pos = round((result_dict[aspect]['positive'] / total) * 100)
            result_dict[aspect]['positive'] = pos
            result_dict[aspect]['negative'] = 100 - pos 


    return {
        'aspects': result_dict,
        'overall': overall
    }


